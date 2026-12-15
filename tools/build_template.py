# -*- coding: utf-8 -*-
"""Builds the MediaPortalExtension.xml template for the Update Control 1.9.1.999 (MP 1.39) rebuild."""
from __future__ import annotations

import copy
import os
import uuid
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OTHER = os.path.join(ROOT, "_other")
SECTIONS = os.path.join(ROOT, "packaging", "sections.xml")
OUT = os.path.join(ROOT, "packaging", "template.xml")
NS = uuid.UUID("7b2e4c1a-9d3f-4a6b-8e2c-5f1a0b9c8d7e")
VERSION = (1, 9, 1, 999)


def relpath(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def version(parent, major, minor, build, revision):
    for tag, value in (("Major", major), ("Minor", minor), ("Build", build), ("Revision", revision)):
        ET.SubElement(parent, tag).text = str(value)
    return parent


def dependency(items, kind, minimum, maximum, warn_only, message):
    item = ET.SubElement(items, "DependencyItem")
    ET.SubElement(item, "Type").text = kind
    ET.SubElement(item, "Id")
    version(ET.SubElement(item, "MinVersion"), *minimum)
    version(ET.SubElement(item, "MaxVersion"), *maximum)
    ET.SubElement(item, "WarnOnly").text = "true" if warn_only else "false"
    ET.SubElement(item, "Message").text = message
    ET.SubElement(item, "Name").text = kind
    ET.SubElement(item, "Condition").text = "None"


def main():
    files = []
    for dirpath, _, names in os.walk(OTHER):
        for name in sorted(names):
            full = os.path.join(dirpath, name)
            dest = os.path.relpath(full, OTHER).replace(os.sep, "\\")
            files.append((relpath(full), dest))
    files.sort(key=lambda f: f[1].lower())

    root = ET.Element("PackageClass")
    ET.SubElement(root, "Version").text = "2.0"

    deps = ET.SubElement(ET.SubElement(root, "Dependencies"), "Items")
    msg = "Update Control 1.9.1.999 targets MediaPortal 1.39. Other MP1 releases are unverified."
    dependency(deps, "MediaPortal", (1, 4, 0, 0), (1, 999, 999, 999), True, msg)
    dependency(deps, "Installer", (1, 4, 0, 0), (1, 999, 999, 999), True, msg)

    root.append(copy.deepcopy(ET.parse(SECTIONS).getroot()))

    general = ET.SubElement(root, "GeneralInfo")
    ET.SubElement(general, "Name").text = "Update Control 1.9.1.999 (MP 1.39)"
    ET.SubElement(general, "Id").text = str(NS)
    ET.SubElement(general, "Author").text = "Micropolis; MediaPortal 1.39 rebuild by gheitmann"
    ET.SubElement(general, "HomePage").text = "https://github.com/gheitmann/UpdateControl"
    ET.SubElement(general, "ForumPage").text = ""
    ET.SubElement(general, "UpdateUrl")
    version(ET.SubElement(general, "Version"), *VERSION)
    ET.SubElement(general, "ExtensionDescription").text = (
        "Process plugin that checks Windows Update for pending software updates when MediaPortal "
        "starts (Windows Update Agent COM API, Microsoft.Update.Session) and publishes the count "
        "as skin properties (#UpdateControl.PendingUpdates, #UpdateControl.Status, "
        "#UpdateControl.LastCheck). Setup dialog in MediaPortal Configuration. Clean-room rebuild "
        "for MediaPortal 1.39 of Update Control (Micropolis).")
    ET.SubElement(general, "VersionDescription").text = (
        "1.9.1.999: clean-room rebuild for MediaPortal 1.39 (the original Update Control has no "
        "public source). Process plugin, AnyCPU, .NET 4.7.2 - check runs in a background thread "
        "at startup; setup dialog with Check now / Open Windows Update / Save. Verified in the "
        "1.39 x64 and x86 clients: Windows Update Agent query returns the pending count and "
        "logs it; installing updates stays in Windows Update (needs admin rights).")
    ET.SubElement(general, "DevelopmentStatus").text = "Stable"
    ET.SubElement(general, "OnlineLocation")
    ET.SubElement(general, "ReleaseDate").text = "2026-12-15T00:00:00"
    ET.SubElement(general, "Tags").text = "windowsupdate,update,system"
    ET.SubElement(general, "Location")
    ET.SubElement(general, "PlatformCompatibility").text = "AnyCPU"

    params = ET.SubElement(ET.SubElement(general, "Params"), "Items")
    for name, value, kind in (("Icon", "", "File"),
                              ("Online Icon", "", "String"),
                              ("Configuration file", "", "Template"),
                              ("Online Screenshots", "", "String"),
                              ("Force to uninstall on update", "no", "Bool")):
        param = ET.SubElement(params, "SectionParam", Name=name)
        ET.SubElement(param, "Value").text = value
        ET.SubElement(param, "ValueType").text = kind

    items = ET.SubElement(ET.SubElement(root, "Groups"), "Items")
    group = ET.SubElement(items, "GroupItem", Name="Default")
    ET.SubElement(group, "ParentGroup")
    ET.SubElement(group, "DisplayName").text = "Main"
    ET.SubElement(group, "DefaulChecked").text = "true"
    ET.SubElement(group, "Description").text = "Update Control process plugin"
    file_items = ET.SubElement(ET.SubElement(group, "Files"), "Items")
    for local, destination in files:
        name = os.path.basename(local)
        item = ET.SubElement(file_items, "FileItem", InstallType="CopyFile",
                             SystemFile="false", Modified="true")
        ET.SubElement(item, "Param1")
        ET.SubElement(item, "UpdateOption").text = "AlwaysOverwrite"
        ET.SubElement(item, "LocalFileName").text = local
        uid = uuid.uuid5(NS, local)
        ET.SubElement(item, "ZipFileName").text = "Installer{CopyFile}\\{%s}-%s" % (uid, name)
        ET.SubElement(item, "DestinationFilename").text = destination

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    ET.ElementTree(root).write(OUT, encoding="utf-8", xml_declaration=True)
    print("%d payload entries -> %s" % (len(files), OUT))


if __name__ == "__main__":
    main()
