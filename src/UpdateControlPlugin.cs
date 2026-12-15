using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Reflection;
using System.Threading;
using System.Windows.Forms;
using System.Xml;
using MediaPortal.Configuration;
using MediaPortal.GUI.Library;

namespace UpdateControl
{
  /// <summary>
  /// MediaPortal 1.39 clean-room rebuild of "Update Control" (0.5 / 1.9.1, Micropolis):
  /// checks Windows Update for pending software updates via the Windows Update Agent
  /// COM API (Microsoft.Update.Session) and exposes the result as skin properties
  /// (#UpdateControl.PendingUpdates / Status / LastCheck). Setup dialog in MediaPortal
  /// Configuration. Installing updates still happens in Windows Update (admin rights).
  /// </summary>
  public class UpdateControlPlugin : IPlugin, ISetupForm
  {
    private const string PropPending = "#UpdateControl.PendingUpdates";
    private const string PropStatus = "#UpdateControl.Status";
    private const string PropLastCheck = "#UpdateControl.LastCheck";

    private static string ConfigFile
    {
      get { return Config.GetFile(Config.Dir.Config, "UpdateControl.xml"); }
    }

    public static bool CheckOnStart
    {
      get
      {
        try
        {
          if (File.Exists(ConfigFile))
          {
            var doc = new XmlDocument();
            doc.Load(ConfigFile);
            XmlElement root = doc.DocumentElement;
            if (root != null && root.HasAttribute("CheckOnStart"))
              return root.GetAttribute("CheckOnStart").Equals("true", StringComparison.OrdinalIgnoreCase);
          }
        }
        catch (Exception ex)
        {
          Log.Error("UpdateControl: cannot read {0}: {1}", ConfigFile, ex.Message);
        }
        return true;
      }
      set
      {
        try
        {
          var doc = new XmlDocument();
          XmlElement root = doc.CreateElement("UpdateControl");
          doc.AppendChild(root);
          root.SetAttribute("CheckOnStart", value ? "true" : "false");
          doc.Save(ConfigFile);
        }
        catch (Exception ex)
        {
          Log.Error("UpdateControl: cannot write {0}: {1}", ConfigFile, ex.Message);
        }
      }
    }

    /// <summary>Returns the number of pending software updates, or -1 on error.</summary>
    public static int CheckUpdates(out string status)
    {
      status = "not checked";
      try
      {
        Type sessionType = Type.GetTypeFromProgID("Microsoft.Update.Session");
        if (sessionType == null)
        {
          status = "Windows Update Agent (Microsoft.Update.Session) not available";
          return -1;
        }
        object session = Activator.CreateInstance(sessionType);
        object searcher = sessionType.InvokeMember("CreateUpdateSearcher", BindingFlags.InvokeMethod, null, session, null);
        Type searcherType = searcher.GetType();
        object result = searcherType.InvokeMember("Search", BindingFlags.InvokeMethod, null, searcher,
                                                  new object[] { "IsInstalled=0 and Type='Software' and IsHidden=0" });
        object updates = result.GetType().InvokeMember("Updates", BindingFlags.GetProperty, null, result, null);
        int count = (int)updates.GetType().InvokeMember("Count", BindingFlags.GetProperty, null, updates, null);
        status = count == 0 ? "Windows is up to date" : count + " update(s) available";
        return count;
      }
      catch (TargetInvocationException tie)
      {
        Exception inner = tie.InnerException ?? tie;
        status = "Windows Update error: " + inner.Message;
        return -1;
      }
      catch (Exception ex)
      {
        status = "Windows Update error: " + ex.Message;
        return -1;
      }
    }

    private static void Publish(int count, string status)
    {
      try
      {
        GUIPropertyManager.SetProperty(PropPending, count < 0 ? "?" : count.ToString());
        GUIPropertyManager.SetProperty(PropStatus, status);
        GUIPropertyManager.SetProperty(PropLastCheck, DateTime.Now.ToString("yyyy-MM-dd HH:mm"));
      }
      catch (Exception ex)
      {
        Log.Error("UpdateControl: cannot set skin properties: {0}", ex.Message);
      }
    }

    public static void RunCheck()
    {
      string status;
      int count = CheckUpdates(out status);
      Publish(count, status);
      Log.Info("UpdateControl: {0} (count={1})", status, count);
    }

    #region IPlugin

    public void Start()
    {
      Log.Info("UpdateControl: starting (MediaPortal 1.39 rebuild 1.9.1.999)");
      if (!CheckOnStart)
      {
        Log.Info("UpdateControl: check on start is disabled ({0})", ConfigFile);
        return;
      }
      var t = new Thread(delegate()
      {
        try { RunCheck(); }
        catch (Exception ex) { Log.Error("UpdateControl: {0}", ex); }
      });
      t.IsBackground = true;
      t.Start();
    }

    public void Stop()
    {
    }

    #endregion

    #region ISetupForm

    public string Author()
    {
      return "Micropolis; MediaPortal 1.39 rebuild by gheitmann";
    }

    public string Description()
    {
      return "Checks Windows Update for pending software updates when MediaPortal starts and publishes the count as skin properties (#UpdateControl.PendingUpdates, Status, LastCheck). Installing updates is done in Windows Update (requires admin rights).";
    }

    public bool DefaultEnabled()
    {
      return false;
    }

    public bool CanEnable()
    {
      return true;
    }

    public int GetWindowId()
    {
      return -1;
    }

    public bool HasSetup()
    {
      return true;
    }

    public string PluginName()
    {
      return "Update Control";
    }

    public void ShowPlugin()
    {
      using (var form = new ConfigForm())
      {
        form.ShowDialog();
      }
    }

    public bool GetHome(out string strButtonText, out string strButtonImage, out string strButtonImageFocus, out string strPictureImage)
    {
      strButtonText = string.Empty;
      strButtonImage = string.Empty;
      strButtonImageFocus = string.Empty;
      strPictureImage = string.Empty;
      return false;
    }

    #endregion

    private class ConfigForm : Form
    {
      private readonly CheckBox _check;
      private readonly Label _result;

      public ConfigForm()
      {
        Text = "Update Control";
        Width = 520;
        Height = 250;
        StartPosition = FormStartPosition.CenterParent;
        FormBorderStyle = FormBorderStyle.FixedDialog;
        MaximizeBox = false;
        MinimizeBox = false;

        var info = new Label();
        info.Left = 12; info.Top = 12; info.Width = 480; info.Height = 48;
        info.Text = "Update Control checks Windows Update (Windows Update Agent) and exposes the number " +
                    "of pending updates as skin properties. Installing updates requires admin rights and " +
                    "is done in Windows Update.";
        Controls.Add(info);

        _check = new CheckBox();
        _check.Left = 12; _check.Top = 68; _check.Width = 480;
        _check.Text = "Check Windows Update when MediaPortal starts";
        _check.Checked = CheckOnStart;
        Controls.Add(_check);

        var checkNow = new Button();
        checkNow.Text = "Check now";
        checkNow.Left = 12; checkNow.Top = 104; checkNow.Width = 110;
        checkNow.Click += delegate
        {
          _result.Text = "Checking Windows Update ...";
          Application.DoEvents();
          string status;
          int count = CheckUpdates(out status);
          _result.Text = status + (count >= 0 ? " (count=" + count + ")" : "");
        };
        Controls.Add(checkNow);

        var openWu = new Button();
        openWu.Text = "Open Windows Update";
        openWu.Left = 130; openWu.Top = 104; openWu.Width = 150;
        openWu.Click += delegate
        {
          try { Process.Start("ms-settings:windowsupdate"); }
          catch (Exception ex) { MessageBox.Show("Cannot open Windows Update: " + ex.Message); }
        };
        Controls.Add(openWu);

        var save = new Button();
        save.Text = "Save";
        save.Left = 330; save.Top = 104; save.Width = 74;
        save.Click += delegate
        {
          CheckOnStart = _check.Checked;
          MessageBox.Show("Saved to " + ConfigFile, "Update Control");
        };
        Controls.Add(save);

        var close = new Button();
        close.Text = "Close";
        close.Left = 410; close.Top = 104; close.Width = 74;
        close.Click += delegate { Close(); };
        Controls.Add(close);

        _result = new Label();
        _result.Left = 12; _result.Top = 144; _result.Width = 480; _result.Height = 48;
        _result.Text = "Last check: (run 'Check now')";
        Controls.Add(_result);
      }
    }
  }
}
