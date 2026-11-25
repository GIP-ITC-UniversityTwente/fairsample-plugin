# SPDX-License-Identifier: GPL-2.0-or-later
"""Write plugins.xml for a self-hosted QGIS plugin repository (field flavour).

    plugin/venv/Scripts/python scripts/make_plugins_xml.py --base-url https://HOST/PATH/ \
        [--zip dist/fairsample_qgis-<ver>-field.zip] [--out dist/plugins.xml]

Fields come from the metadata.txt inside the zip. --base-url is required (the folder
the zip will be served from, no default: nothing is invented). The download URL is
<base-url>/<zip file name>. Nothing is published or uploaded; copy plugins.xml and the
zip to the host yourself. In QGIS: Plugins > Manage > Settings > Add the plugins.xml URL.
"""
import argparse
import configparser
import datetime
import io
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = "fairsample_qgis"

# metadata.txt key -> plugins.xml element
FIELDS = (("description", "description"), ("about", "about"),
          ("qgisminimumversion", "qgis_minimum_version"),
          ("qgismaximumversion", "qgis_maximum_version"),
          ("homepage", "homepage"), ("author", "author_name"),
          ("tracker", "tracker"), ("repository", "repository"),
          ("tags", "tags"), ("category", "category"), ("icon", "icon"),
          ("experimental", "experimental"), ("deprecated", "deprecated"))
REQUIRED_META = ("name", "version", "qgisminimumversion", "description", "author")


def default_zip():
    with open(os.path.join(ROOT, PKG, "metadata.txt"), encoding="utf-8") as f:
        cp = configparser.ConfigParser(interpolation=None)
        cp.read_file(f)
    return os.path.join(ROOT, "dist", "%s-%s-field.zip" % (PKG, cp["general"]["version"].strip()))


def read_zip_metadata(zip_path):
    with zipfile.ZipFile(zip_path) as z:
        text = z.read(PKG + "/metadata.txt").decode("utf-8")
    cp = configparser.ConfigParser(interpolation=None)
    cp.read_file(io.StringIO(text))
    return dict(cp["general"])


def build_xml(meta, zip_name, base_url, now=None):
    """The plugins.xml document as an ElementTree root."""
    gone = [k for k in REQUIRED_META if not meta.get(k, "").strip()]
    if gone:
        raise ValueError("metadata.txt is missing: " + ", ".join(gone))
    if not base_url.lower().startswith(("http://", "https://")):
        raise ValueError("--base-url must start with http:// or https://")
    now = now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    version = meta["version"].strip()
    root = ET.Element("plugins")
    plugin = ET.SubElement(root, "pyqgis_plugin",
                           {"name": meta["name"].strip(), "version": version})
    for key, tag in FIELDS:
        value = meta.get(key, "").strip()
        if value:
            ET.SubElement(plugin, tag).text = value
    ET.SubElement(plugin, "version").text = version
    ET.SubElement(plugin, "file_name").text = zip_name
    ET.SubElement(plugin, "download_url").text = base_url.rstrip("/") + "/" + zip_name
    ET.SubElement(plugin, "uploaded_by").text = meta["author"].strip()
    ET.SubElement(plugin, "create_date").text = now
    ET.SubElement(plugin, "update_date").text = now
    return root


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base-url", required=True,
                    help="folder URL the zip is served from (required; no default)")
    ap.add_argument("--zip", default=None, help="the field zip (default: dist/ one)")
    ap.add_argument("--out", default=None, help="default: plugins.xml next to the zip")
    args = ap.parse_args(argv)
    zip_path = os.path.abspath(args.zip or default_zip())
    if not os.path.isfile(zip_path):
        print("Cannot write plugins.xml: %s not found. Build it first: "
              "make_plugin_zip.py --flavour field" % zip_path)
        return 1
    if not zip_path.endswith("-field.zip"):
        print("Cannot write plugins.xml: %s is not a field zip (*-field.zip)." % zip_path)
        return 1
    try:
        root = build_xml(read_zip_metadata(zip_path), os.path.basename(zip_path), args.base_url)
    except (ValueError, KeyError, zipfile.BadZipFile) as e:
        print("Cannot write plugins.xml: %s" % e)
        return 1
    out = args.out or os.path.join(os.path.dirname(zip_path), "plugins.xml")
    ET.indent(root)
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
    print("Wrote %s (download URL %s/%s)" % (out, args.base_url.rstrip("/"),
                                             os.path.basename(zip_path)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
