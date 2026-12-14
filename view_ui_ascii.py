
from PySide6.QtGui import QImage

path = r"peri_magnetics\data\cores\drawings\ui.png"

image = QImage(path)

if image.isNull():
    print("ERROR: ui.png를 읽을 수 없습니다.")
else:
    print("Image size:", image.width(), "x", image.height())

    image = image.scaled(100, 60)
    image = image.convertToFormat(QImage.Format.Format_Grayscale8)

    chars = " .:-=+*#%@"

    for y in range(image.height()):
        line = ""
        for x in range(image.width()):
            value = image.constBits()[y * image.bytesPerLine() + x]
            index = value * (len(chars) - 1) // 255
            line += chars[index]
        print(line)
