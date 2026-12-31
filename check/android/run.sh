#!/bin/bash
# run.sh <api> <results> [part ...] : on GitHub's Linux machine: makes an emulator with this Android version and runs check.py in it
set -e; API=$1; OUT=$2; shift 2; D=$(cd "$(dirname "$0")" && pwd); S=${ANDROID_HOME:-/usr/local/lib/android/sdk}; export PATH=$S/platform-tools:$S/emulator:$S/cmdline-tools/latest/bin:$PATH; mkdir -p "$OUT"; exec > >(tee -a "$OUT/run.txt") 2>&1; export ANDROID_AVD_HOME=$HOME/avd ANDROID_EMULATOR_HOME=$HOME/avd; mkdir -p "$ANDROID_AVD_HOME"
echo 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"' | sudo tee /etc/udev/rules.d/99-kvm4all.rules > /dev/null; sudo udevadm control --reload-rules; sudo udevadm trigger --name-match=kvm
sdkmanager --list 2>/dev/null | grep -o 'system-images;android-[^ ]*;google_apis;x86_64' | sort -u > "$OUT/images.txt" || true
IMG=$(grep -E "android-$API(\.[0-9]+)?;google_apis;" "$OUT/images.txt" | tail -1); [ -n "$IMG" ] || { echo "no image for API $API" | tee "$OUT/log.txt"; exit 0; }; echo "$IMG"
(yes || true) | sdkmanager --install platform-tools emulator "$IMG" > /tmp/sdk.txt 2>&1 || { tail -c 1500 /tmp/sdk.txt; exit 1; }
echo no | avdmanager create avd -f -n t -k "$IMG" -d pixel_6 | tail -2; printf 'hw.ramSize=4096\nhw.keyboard=yes\ndisk.dataPartition.size=6G\n' >> "$ANDROID_AVD_HOME/t.avd/config.ini"
emulator -accel-check | tail -2 || true; (nohup emulator -avd t -no-window -gpu swiftshader_indirect -no-snapshot -noaudio -no-boot-anim -cores 4 > "$OUT/emulator.txt" 2>&1 &)
timeout 420 adb wait-for-device; for i in $(seq 200); do [ "$(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && break; sleep 2; done; sleep 8; adb root > /dev/null || true; sleep 4; adb wait-for-device
adb shell 'setprop persist.sys.timezone Asia/Kolkata; settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global animator_duration_scale 0; settings put system screen_off_timeout 1800000; svc power stayon true; input keyevent 82; settings put secure immersive_mode_confirmations confirmed' || true
python3 -m pip install -q --break-system-packages pillow || python3 -m pip install -q pillow; python3 "$D/check.py" "$API" "$OUT" "$@"; adb emu kill > /dev/null 2>&1 || true
