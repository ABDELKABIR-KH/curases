# Curases Handy for Ubuntu

Extract the archive and open a terminal in the extracted Curases-Handy folder.
Run as your regular GNOME desktop user. Requires Python 3 and python3-gi.

```sh
./manage.py install
```

The default size is 32 pixels. For another size, use `./manage.py install --size 48`.
The theme includes 24, 32, 48 and 64 pixel artwork. GNOME and applications
choose the cursor state. The web engine's pointer physics and automatic
mouse-down changes do not run on Linux. Some apps supply their own cursors.
Reopen an app if it still shows its previous pointer.

To remove the theme and restore the saved settings, run

```sh
./manage.py uninstall
```

If you deleted the extracted archive, the same command is available at
`~/.local/share/icons/Curases-Handy/manage.py uninstall` on a standard Ubuntu
desktop. If you have already switched to another theme, uninstall leaves
your current cursor settings alone.
