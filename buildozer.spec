[app]
title = Vex
package.name = vex
package.domain = org.vex
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy,requests,urllib3,charset_normalizer,idna,certifi,android
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 31
android.minapi = 21
android.ndk = 25b
android.sdk = 24
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
