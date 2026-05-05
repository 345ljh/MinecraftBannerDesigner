import cv2

color = {
    "white": [239, 239, 239],
    "orange": [239, 124, 28],
    "magenta": [216, 84, 205],
    "light_blue": [68, 194, 236],
    "yellow": [227, 191, 66],
    "lime": [126, 197, 31],
    "pink": [241, 134, 164],
    "gray": [69, 77, 80],
    "light_gray": [169, 169, 169],
    "cyan": [24, 169, 169],
    "purple": [147, 54, 198],
    "blue": [65, 74, 184],
    "brown": [142, 91,54],
    "green": [101, 134, 24],
    "red": [191, 50, 40],
    "black": [30, 30, 30],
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

def getIcon(n = ""):
    if icon == {}:
        for name in type:
            image = cv2.imread("images/patterns/" + name + ".png", cv2.IMREAD_UNCHANGED)
            # image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)[1:21, 1:21]
            image = image[1:41, 1:21, 3]
            icon[name] = image
    if n == "":
        return icon
    else:
        return icon[n]

if __name__ == "__main__":
    named_window = cv2.namedWindow("aaa")
    # print(getIcon()["vh"])
    cv2.imshow("aaa", getIcon("rud"))
    cv2.waitKey(0)