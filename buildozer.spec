[app]
title = Rose Valley Helper
package.name = rosevalleyhelper
package.domain = org.rosevalley
source.dir = .
source.include_exts = py,ttf
version = 1.0
requirements = python3==3.11.5,hostpython3==3.11.5,kivy==2.3.0
orientation = portrait
fullscreen = 0
android.archs = arm64-v8a, armeabi-v7a
android.api = 33
android.minapi = 21
android.accept_sdk_license = True
android.allow_backup = True

[buildozer]
log_level = 1
warn_on_root = 1
