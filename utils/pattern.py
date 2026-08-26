import cv2
import numpy as np
from PIL import Image
import os, sys

color = {
    "white": [249, 255, 254],
    "orange": [249, 128, 29],
    "magenta": [199, 78, 189],
    "light_blue": [58, 179, 218],
    "yellow": [254, 216, 61],
    "lime": [128, 199, 31],
    "pink": [243, 139, 170],
    "gray": [71, 79, 82],
    "light_gray": [157, 157, 151],
    "cyan": [22, 156, 156],
    "purple": [137, 50, 184],
    "blue": [60, 68, 170],
    "brown": [131, 84, 50],
    "green": [94, 124, 22],
    "red": [176, 46, 38],
    "black": [29, 29, 33],
    "none": [255, 255, 255]
}

color_name = ["white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black", "none"]

type = [
    "no", "bl", "br", "tl", "tr", "bs", 
    "ts", "ls", "rs", "cs", "ms", "drs", 
    "dls", "ss", "cr", "sc", "bt", "tt", 
    "bts", "tts", "ld", "rd", "lud", "rud", 
    "mc", "mr", "vh", "hh", "vhr", "hhb", 
    "bo", "cbo", "gra", "gru", "bri", "flo", 
    "cre", "sku", "moj", "glb", "pig", 'gst',
    'fow'
]

advanced_type = [
    'no', 'square_bottom_left', 'square_bottom_right', 'square_top_left', 'square_top_right', 'stripe_bottom',
    'stripe_top', 'stripe_left', 'stripe_right', 'stripe_center', 'stripe_middle', 'stripe_downright',
    'stripe_downleft', 'small_stripes', 'cross', 'straight_cross', 'triangle_bottom', 'triangle_top',
    'triangles_bottom', 'triangles_top', 'diagonal_left', 'diagonal_up_right', 'diagonal_up_left', 'diagonal_right',
    'circle', 'rhombus', 'half_vertical', 'half_horizontal', 'half_vertical_right', 'half_horizontal_bottom',
    'border', 'curly_border', 'gradient', 'gradient_up', 'bricks', 'flower',
    'creeper', 'skull', 'mojang', 'globe', 'piglin', 'guster',
    'flow'
]

type_support_version = [  # 图案支持的最低版本(按照Toolbox中图案版本ComboBox下标)
    0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 1,
    1, 1, 1, 1, 2, 3,
    3
]

# 多键操作添加非空图案
multi_operation = [
    "none", "zzz", "ccc", "qqq", "eee", "zxc",
    "qwe", "qaz", "edc", "wsx", "asd", "qsc",
    "esz", "wswsw", "qcez", "adwx", "zscz", "qesq",
    "azscd", "aqsed", "qezq", "czec", "zqcz", "ecqe",
    "sss", "awdxa", "qwxzq", "qedaq", "wecxw", "adcza",
    "qeczq", "qezc", "wwwx", "xxxw", "wssx", "swdxa",
    "qezsc", "wacdz", "edazc", "wdcza", "adada", "wadx",
    "sdeqz"
]
# 依次判断multi_operation是否一个字符串是另一个子串
def moj():
    for i in range(len(multi_operation)):
        for j in range(len(multi_operation)):
            if i == j:
                continue
            if multi_operation[i] in multi_operation[j]:
                print(multi_operation[i], multi_operation[j])
# moj()

# 水平翻转对应组合
horizonal_flip_pair = [
0, 2, 1, 4, 3, 5, 
6, 8, 7, 9, 10, 12, 
11, 13, 14, 15, 16, 17, 
18, 19, 23, 22, 21, 20, 
24, 25, 28, 27, 26, 29, 
30, 31, 32, 33, 34, 35, 
36, 37, 38, 39, 40
]

# 垂直翻转对应组合
vertical_flip_pair = [
0, 3, 4, 1, 2, 6,
5, 7, 8, 9, 10, 12,
11, 13, 14, 15, 17, 16,
19, 18, 22, 23, 20, 21,
24, 25, 26, 29, 28, 27,
30, 31, 33, 32, 34, 35,
36, 37, 38, 39, 40
]

icon = {}
_shade_map = None

def _load_all_icons():
    global icon, _shade_map
    if icon:
        return
    
    def resource_path(relative_path):
        """获取资源的绝对路径，始终从exe所在目录加载"""
        if getattr(sys, 'frozen', False):
            # 打包后的环境，获取exe所在目录
            base_path = os.path.dirname(sys.executable)
        else:
            # 开发环境，获取当前文件所在目录
            base_path = os.path.dirname(os.path.abspath(__file__))
        
        return os.path.join(base_path, relative_path)
    
    img_dir = resource_path(os.path.join("..", "images"))  # 开发使用
    # img_dir = resource_path("images")  # 导出exe使用

    patterns_dir = os.path.join(img_dir, "patterns")
    for name in type:
        img_path = os.path.join(patterns_dir, name + ".png")
        if os.path.exists(img_path):
            try:
                with Image.open(img_path) as img:
                    img = img.convert("RGBA")
                    arr = np.array(img)
                    if arr.shape[0] >= 41 and arr.shape[1] >= 21:
                        L = arr[1:41, 1:21, 0].astype(np.float32) / 255.0
                        A = arr[1:41, 1:21, 3].astype(np.float32) / 255.0
                        icon[name] = (L, A)  # L, A分别读取图案灰度与透明度
            except Exception:
                pass
    base_path = os.path.join(img_dir, "base.png")
    if os.path.exists(base_path):
        try:
            with Image.open(base_path) as img:
                base_arr = np.array(img.convert("RGBA"))
                if base_arr.shape[0] >= 41 and base_arr.shape[1] >= 21:
                    _shade_map = base_arr[1:41, 1:21, 0].astype(np.float32) / 255.0
        except Exception:
            pass
    if _shade_map is None:
        _shade_map = np.ones((40, 20), dtype=np.float32)

def getIcon(n=""):
    _load_all_icons()
    if n == "":
        return {k: (v[1] * 255).astype(np.uint8) for k, v in icon.items()}
    else:
        if n in icon:
            return (icon[n][1] * 255).astype(np.uint8)
        return None

def getIconData(n):
    _load_all_icons()
    if n in icon:
        return icon[n]
    return None

def getShadeMap():
    _load_all_icons()
    return _shade_map

if __name__ == "__main__":
    named_window = cv2.namedWindow("aaa")
    # print(getIcon()["vh"])
    cv2.imshow("aaa", getIcon("rud"))
    cv2.waitKey(0)