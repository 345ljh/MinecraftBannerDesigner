from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
import utils.DataStorage as DataStorage
import utils.tools as tools

import ui_banner_to_text

class BannerToText(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = ui_banner_to_text.Ui_BannerToText()
        self.setWindowIcon(QIcon("images/icon.png"))
        self.ui.setupUi(self)
        self.__setupStyles()

        self.ui.GenerateButton.clicked.connect(self.GenerateText)

    def __setupStyles(self):
        """统一设置应用样式表"""
        # 加载字体
        font_id = QFontDatabase.addApplicationFont("./images/VonwaonBitmap-16px.ttf")
        font_families = QFontDatabase.applicationFontFamilies(font_id)
        pix_font_family = font_families[0] if font_families else "Arial"
        # 应用样式表到整个应用
        import utils.stylesheet
        self.setStyleSheet(utils.stylesheet.style_sheet)
        for text_edit in self.findChildren(QTextEdit):
            text_edit.document().setDefaultFont(QFont(pix_font_family))

    def GenerateText(self):
        output_text = ""
        banner_loop = 0
        # 多层遍历
        output_text += self.ui.DesignStartText.toPlainText()

        for banner_id in DataStorage.get_instance().current_design_patterns:
            banner_len, banner_list = tools.StrBannerToList(DataStorage.get_instance().current_design_patterns[banner_id])

            banner_text = self.ui.BannerStartText.toPlainText()

            for pattern_idx in range(banner_len):
                pattern_text = self.ui.PatternContentText.toPlainText()
                # todo: 替换步骤变量

                if pattern_idx != banner_len - 1:  # 若不是最后一个
                    pattern_text += self.ui.PatternMiddleText.toPlainText()
                banner_text += pattern_text

            banner_text += self.ui.BannerEndText.toPlainText()

            # todo: 替换旗帜变量

            if banner_loop != len(DataStorage.get_instance().current_design_patterns) - 1:  # 若不是最后一个
                banner_text += self.ui.BannerMiddleText.toPlainText()
                banner_loop += 1

            output_text += banner_text

        output_text += self.ui.DesignEndText.toPlainText()

        # todo: 替换设计变量

        print(output_text)


# 使用示例
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    
    app = QApplication(sys.argv)

    bannerToText = BannerToText()
    bannerToText.show()
    
    sys.exit(app.exec_())