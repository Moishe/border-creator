for file in ~/Desktop/for-borders-large/*.jpg; do
  uv run python mold_main.py --desaturate 0.6 --brightness 0.8 --create-final --mirror-slices --corner-interval 256 --background-color "#000000" --create-corners "$file" 1:16 10 "#000000" ./config.json "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles" ./with-borders-large
done
