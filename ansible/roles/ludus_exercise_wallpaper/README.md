# `ryokubaka.ludus_exercise_wallpaper`

Replaces the default Ludus VM background image on Windows and Linux exercise VMs with a scenario-branded corporate wallpaper (**Iron Water Municipal Authority** by default).

## What it does

- **Windows**: Installs `ironwater-wallpaper.jpg` (1920×1080) under `C:\ProgramData\ExerciseBranding\wallpaper.jpg`, overwrites stock Ludus background files in `C:\ludus\background\`, disables the stock Ludus `bginfo` Run entry so the red Ludus background does not return, updates every loaded user hive plus `C:\Users\Default\NTUSER.DAT` for future domain logins, registers a machine-wide logon refresh script, and immediately refreshes any currently signed-in desktop.
- **Linux**: Installs the wallpaper to `/usr/share/backgrounds/ironwater-wallpaper.jpg` and applies XFCE and GNOME desktop overrides when those desktop environments are present.

## Variables

| Variable | Default | Description |
|---|---|---|
| `ludus_exercise_wallpaper_file` | `"ironwater-wallpaper.jpg"` | Wallpaper image file in `files/` or on the Ansible controller |
| `ludus_exercise_wallpaper_win_dir` | `"C:\\ProgramData\\ExerciseBranding"` | Destination directory on Windows |
| `ludus_exercise_wallpaper_linux_path` | `"/usr/share/backgrounds/ironwater-wallpaper.jpg"` | Destination path on Linux |
| `ludus_exercise_wallpaper_disable_ludus_bginfo` | `true` | Remove Ludus's stock `bginfo` Run key so it does not overwrite the corporate wallpaper |
