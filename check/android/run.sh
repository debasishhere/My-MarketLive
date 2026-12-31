#!/bin/bash
# run.sh <api> <results> [part ...] : on GitHub's Linux machine: makes an emulator with this Android version and runs check.py in it
set -e; API=$1; OUT=$2; shift 2; D=$(cd "$(dirname "$0")" && pwd); S=${ANDROID_HOME:-/usr/local/lib/android/sdk}; export PATH=$S/platform-tools:$S/emulator:$S/cmdline-tools/latest/bin:$PATH; mkdir -p "$OUT"; exec > >(tee -a "$OUT/run.txt") 2>&1; export ANDROID_AVD_HOME=$HOME/avd ANDROID_EMULATOR_HOME=$HOME/avd; mkdir -p "$ANDROID_AVD_HOME"
echo 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"' | sudo tee /etc/udev/rules.d/99-kvm4all.rules > /dev/null; sudo udevadm control --reload-rules; sudo udevadm trigger --name-match=kvm
sdkmanager --list 2>/dev/null | grep -o 'system-images;android-[^ ]*;google_apis;x86_64' | sort -u > "$OUT/images.txt" || true
IMG=$(grep -E "android-$API(\.[0-9]+)?;google_apis;" "$OUT/images.txt" | tail -1); [ -n "$IMG" ] || { echo "no image for API $API" | tee "$OUT/log.txt"; exit 0; }; echo "$IMG"
(yes || true) | sdkmanager --install platform-tools emulator "$IMG" > /tmp/sdk.txt 2>&1 || { tail -c 1500 /tmp/sdk.txt; exit 1; }
echo no | avdmanager create avd -f -n t -k "$IMG" -d pixel_6 | tail -2; printf 'hw.ramSize=4096\nhw.keyboard=yes\ndisk.dataPartition.size=6G\n' >> "$ANDROID_AVD_HOME/t.avd/config.ini"
emulator -accel-check | tail -2 || true
# Since 31 Dec 2026, 9:40 am IST, the emulator freezes in 6 of 10 starts about a minute after an app was opened, with Android 13 to 16 and with every version of the app.
# So it is started, warmed up with the app, and started again when it has frozen.
for try in 1 2 3 4 5 6; do (sleep 60; for k in 1 2 3 4 5 6 7 8; do adb shell 'svc wifi disable; svc data disable'; sleep 20; done) > /dev/null 2>&1 &
  (nohup emulator -avd t -no-window -gpu swiftshader_indirect -no-snapshot -noaudio -no-boot-anim -cores 4 > "$OUT/emulator.txt" 2>&1 &)
  timeout 420 adb wait-for-device; for i in $(seq 200); do [ "$(timeout 20 adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && break; sleep 2; done; sleep 8; adb root > /dev/null || true; sleep 4; timeout 60 adb wait-for-device || true
  for p in com.google.android.gms com.google.android.gsf com.android.vending com.google.android.apps.messaging com.google.android.googlequicksearchbox com.google.android.apps.wellbeing com.google.android.as; do timeout 20 adb shell pm disable-user --user 0 $p; done > /dev/null 2>&1 || true
  timeout 60 adb install -r "$D/old.apk" > /dev/null 2>&1 || true; timeout 30 adb shell am start -n com.debasish.mymarketlive/.MainActivity > /dev/null 2>&1 || true; sleep 80
  if [ "$(timeout 15 adb shell echo alive 2>/dev/null | tr -d '\r')" = alive ] && timeout 30 adb shell dumpsys window > /dev/null 2>&1; then echo "start $try: it runs"; timeout 60 adb uninstall com.debasish.mymarketlive > /dev/null 2>&1 || true; break; fi
  echo "start $try: frozen, once more"; pkill -9 -f qemu-system || true; sleep 6; adb kill-server; sleep 2; adb start-server > /dev/null 2>&1; rm -f "$ANDROID_AVD_HOME"/t.avd/*.lock
done
adb shell 'setprop persist.sys.timezone Asia/Kolkata; settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global animator_duration_scale 0; settings put system screen_off_timeout 1800000; svc power stayon true; input keyevent 82; settings put secure immersive_mode_confirmations confirmed' || true
python3 -m pip install -q --break-system-packages pillow || python3 -m pip install -q pillow; (while sleep 3; do echo "$(date +%T) $(ps -eo rss,pcpu,comm --sort=-rss | sed -n 2,4p | tr -s ' ' | tr '\n' ';') free $(free -m | awk 'NR==2{print $7}')"; done > "$OUT/host.txt" 2>&1 &); (adb logcat -v time > /tmp/logcat-all.txt 2>&1 &)
python3 "$D/check.py" "$API" "$OUT" "$@"; tail -c 300000 /tmp/logcat-all.txt > "$OUT/logcat-end.txt"; sudo dmesg | tail -40 > "$OUT/dmesg.txt" 2>&1 || true; ls -la /tmp/*.core core* 2>/dev/null >> "$OUT/dmesg.txt" || true; adb emu kill > /dev/null 2>&1 || true
