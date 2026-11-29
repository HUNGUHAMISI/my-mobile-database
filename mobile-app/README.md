# Android WebView app

1. Open the `mobile-app` folder in Android Studio.
2. Wait for Gradle sync. Install Android SDK Platform 35 and a compatible JDK if Android Studio requests them.
3. In `app/src/main/java/com/example/myapp/MainActivity.java`, replace `SERVER_URL` with your deployed HTTPS Flask URL.
4. Replace the example host in `shouldOverrideUrlLoading` with the same real host (without `https://`).
5. Build > Build Bundle(s) / APK(s) > Build APK(s). Android Studio writes the APK under `app/build/outputs/apk/debug/`.

The APK is not prebuilt in this ZIP because APK compilation requires the Android SDK/Gradle build environment. Do not use an HTTP server for real student data.
