from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
import sys
import numpy as np

import ui_single_banner_designer
import PatternSelector
import utils.AdaptiveManager as AdaptiveManager
import utils.pattern as pattern
import utils.tools as tools
from collections import deque

class BannerDisplayer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: white; border: 1px solid black;")
        self.background_color = QColor(255, 255, 255)
        self.patterns_data = []
        
    def setBackgroundColor(self, color):
        self.background_color = color
        self.update()
        
    def setPatternsData(self, patterns_data):
        self.patterns_data = patterns_data
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        banner_img = self._render_banner()
        if banner_img is not None:
            h, w, ch = banner_img.shape
            bytes_per_line = ch * w
            qimg = QImage(banner_img.tobytes(), w, h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qimg).scaled(
                self.width(), self.height(), Qt.KeepAspectRatio, Qt.FastTransformation
            )
            painter.drawPixmap(self.rect(), pixmap)
        painter.setPen(QPen(QColor(0, 0, 0), 1))
        painter.drawRect(0, 0, self.width(), self.height())
        painter.end()

    def _render_banner(self):
        shade_map = pattern.getShadeMap()  # 背景图
        image = np.ones((40, 20, 3), dtype=np.float32)
        r, g, b, _ = self.background_color.getRgb()
        image[:, :, 0] = r / 255.0
        image[:, :, 1] = g / 255.0
        image[:, :, 2] = b / 255.0
        shade_3d = shade_map[:, :, np.newaxis]
        image = image * shade_3d
        for index in range(len(self.patterns_data)):
            r, g, b = pattern.color[self.patterns_data[index][0]]
            style_index = self.patterns_data[index][1]
            pattern_name = pattern.type[style_index]
            icon_data = pattern.getIconData(pattern_name)
            if icon_data is not None:
                L, A = icon_data
                pc = np.array([r / 255.0, g / 255.0, b / 255.0], dtype=np.float32)
                L_3d = L[:, :, np.newaxis]
                A_3d = A[:, :, np.newaxis]
                image = image * (1 - A_3d) + (L_3d * pc) * A_3d  # 新图 = 原图*(1-透明度) + 图案灰度*颜色*透明度
        image = np.clip(image * 255, 0, 255).astype(np.uint8)
        return image


class SingleBannerDesigner(QWidget):
    PatternChanged = pyqtSignal()
    BannerUpdated = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.ui = ui_single_banner_designer.Ui_SingleBannerDesigner()
        self.ui.setupUi(self)
        self.pattern_len = 0
        self.operation_history_deque = deque(maxlen=11)
        self.operation_redo_deque = deque(maxlen=10)
        self.clipboard = ""

        # 替换原有的 BannerPainter 为自定义控件
        self.__replaceBannerPainter()

        # 实现comboBox中选项背景带颜色
        model = QStandardItemModel()
        for key in pattern.color:
            # self.ui.BannerColorComboBox.addItem(key)
            item = QStandardItem(key)
            item.setBackground(QColor(*pattern.color[key]))
            gray = int((pattern.color[key][0] + pattern.color[key][1] + pattern.color[key][2]) / 3)
            item.setForeground(gray >= 128 and QColor(0, 0, 0) or QColor(255, 255, 255))
            model.appendRow(item)


        # 底色选项
        self.ui.BannerColorComboBox.setModel(model)

        # 处理图案染色对象
        while self.ui.PatternVLayout.count():
            item = self.ui.PatternVLayout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(self.ui.scrollAreaWidgetContents)
        self.ui.verticalLayoutWidget.deleteLater()
        self.ui.PatternVLayout = QVBoxLayout(self.ui.scrollAreaWidgetContents)
        
        self.ui.scrollArea.setWidgetResizable(True)
        self.ui.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded) 
        self.ui.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.ui.scrollAreaWidgetContents.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.ui.PatternVLayout.setAlignment(Qt.AlignTop)
        self.ui.PatternVLayout.setSpacing(5)

        self.ui.BannerColorComboBox.currentIndexChanged.connect(self.ChangePattern)
        self.ui.AddButton.clicked.connect(self.AddPattern)
        self.ui.ClearButton.clicked.connect(self.ClearPattern)
        self.ui.UndoButton.clicked.connect(self.Undo)
        self.ui.RedoButton.clicked.connect(self.Redo)
        self.ui.CopyButton.clicked.connect(self.CopyPattern)
        self.ui.PasteButton.clicked.connect(self.PastePattern)
        self.ui.UpdateButton.clicked.connect(self.UpdateBanner)
        self.ui.HorizonalFlipButton.clicked.connect(self.HorizonalFlip)
        self.ui.VerticalFlipButton.clicked.connect(self.VerticalFlip)

        self.adaptive_components = [self.banner_displayer] + self.findChildren(QLabel) \
         + self.findChildren(QPushButton) + self.findChildren(QComboBox) + self.findChildren(QScrollArea) \
         + self.findChildren(QCheckBox) + self.findChildren(QScrollBar)
        self.adaptive_manager = AdaptiveManager.AdaptiveManager(self, self.adaptive_components)
    
    def resizeEvent(self, a0):
        super().resizeEvent(a0)
        self.adaptive_manager.AdaptiveResize()
        r = self.adaptive_manager.getCurrentRatio()
        self.ui.PatternVLayout.setSpacing(int(PatternSelector.PatternSelector().height() * r[1]))
        self.ui.PatternVLayout.setContentsMargins(0, 0, 0, int(PatternSelector.PatternSelector().height() * r[1]))  # 使滚轮能显示所有控件

    def __replaceBannerPainter(self):
        old_widget = self.ui.BannerPainter
        parent = old_widget.parent()
        
        if parent and hasattr(parent, 'layout') and parent.layout():
            layout = parent.layout()
            
            # 找到 old_widget 在布局中的位置
            for i in range(layout.count()):
                item = layout.itemAt(i)
                if item.widget() == old_widget:
                    # 创建自定义控件
                    self.banner_displayer = BannerDisplayer(parent)
                    
                    # 复制属性
                    min_size = old_widget.minimumSize()
                    max_size = old_widget.maximumSize()
                    min_width = max(min_size.width(), 1)
                    min_height = max(min_size.height(), 1)
                    max_width = max(max_size.width(), 1) if max_size.width() > 0 else 16777215
                    max_height = max(max_size.height(), 1) if max_size.height() > 0 else 16777215
                    print(min_width, min_height)
                    self.banner_displayer.setMinimumSize(min_width, min_height)
                    self.banner_displayer.setMaximumSize(max_width, max_height)
                    
                    # 替换控件
                    layout.replaceWidget(old_widget, self.banner_displayer)
                    old_widget.deleteLater()
                    break
        else:
            # 如果没有布局，直接替换
            self.banner_displayer = BannerDisplayer(old_widget.parent())
            self.banner_displayer.setGeometry(old_widget.geometry())
            old_widget.deleteLater()

    def __bannerDisplay(self):
        '''直接读取控件中的index进行渲染'''
        self.PatternChanged.emit()
        if self.ui.BannerColorComboBox.currentIndex() != 16:
            # 设置背景颜色
            bg_color = QColor(*pattern.color[self.ui.BannerColorComboBox.currentText()])
            self.banner_displayer.setBackgroundColor(bg_color)
            
            # 设置图案
            patterns_data = []
            for pattern_index in range(self.pattern_len):
                patterns_data.append([
                    self.ui.PatternVLayout.itemAt(pattern_index).widget().ui.ColorComboBox.currentText(),  # color_text
                    self.ui.PatternVLayout.itemAt(pattern_index).widget().button_group.checkedId()  # type_index
                ])

            self.banner_displayer.setPatternsData(patterns_data)
        else:
            # 空旗帜
            self.banner_displayer.setBackgroundColor(QColor(230, 230, 230))
            self.banner_displayer.setPatternsData([])

    def ChangePattern(self):
        '''修改图案'''
        # 实际上读取控件index在LoadBanner中运行, 此处是对接口进行封装
        b = self.GetBanner(isStr=True)
        self.operation_history_deque.append(b)
        self.operation_redo_deque.clear()
        self.LoadBanner(b)

    def AddPattern(self, pattern: int=0):
        '''添加图案'''
        b = self.GetBanner()
        b.append(int(pattern))
        b.append(0)
        b = tools.ListToStrBanner(b)
        self.operation_history_deque.append(b)
        self.operation_redo_deque.clear()
        self.LoadBanner(b)
    
    def SetLastPatternColor(self, color: int):
        '''设置最后一个图案颜色'''
        b = self.GetBanner()
        if len(b) > 1:
            b[2*self.pattern_len] = color
            b = tools.ListToStrBanner(b)
            self.operation_history_deque.append(b)
            self.operation_redo_deque.clear()
            self.LoadBanner(b)

    def OperatePattern(self, id: int, operation: int):
        '''图案顺序调整或删除'''
        if operation == 0:
            # 对应id和上面一个交换
            if id != 0:
                b = self.GetBanner()
                b[2*id-1], b[2*id], b[2*id+1], b[2*id+2] = b[2*id+1], b[2*id+2], b[2*id-1], b[2*id]
                b = tools.ListToStrBanner(b)
                self.operation_history_deque.append(b)
                self.operation_redo_deque.clear()
                self.LoadBanner(b)
        if operation == 1:
            # 对应id和下面一个交换
            if id != self.pattern_len - 1:
                b = self.GetBanner()
                b[2*id+1], b[2*id+2], b[2*id+3], b[2*id+4] = b[2*id+3], b[2*id+4], b[2*id+1], b[2*id+2]
                b = tools.ListToStrBanner(b)
                self.operation_history_deque.append(b)
                self.operation_redo_deque.clear()
                self.LoadBanner(b)
        if operation == 2:
            # 删除对应id
            b = self.GetBanner()
            del b[2*id+1:2*id+3]
            b = tools.ListToStrBanner(b)
            self.operation_history_deque.append(b)
            self.operation_redo_deque.clear()
            self.LoadBanner(b)

    def HorizonalFlip(self):
        '''水平翻转'''
        b = self.GetBanner()
        for i in range(self.pattern_len):
            b[2*i+1] = pattern.horizonal_flip_pair[b[2*i+1]]
        self.LoadBanner(tools.ListToStrBanner(b))

    def VerticalFlip(self):
        '''垂直翻转'''
        b = self.GetBanner()
        for i in range(self.pattern_len):
            b[2*i+1] = pattern.vertical_flip_pair[b[2*i+1]]
        self.LoadBanner(tools.ListToStrBanner(b))

    def ClearPattern(self):
        '''清空图案'''
        b = tools.ListToStrBanner([self.GetBanner()[0]])
        self.operation_history_deque.append(b)
        self.operation_redo_deque.clear()
        self.LoadBanner(b)

    def CopyPattern(self):
        '''复制图案'''
        self.clipboard = self.GetBanner(isStr=True)

    def PastePattern(self):
        '''粘贴图案'''
        if self.clipboard != "":
            self.operation_history_deque.append(self.GetBanner(isStr=True))
            self.LoadBanner(self.clipboard)

    def UpdateBanner(self):
        self.BannerUpdated.emit()

    def LoadBanner(self, str_banner, isNew=False):
        '''加载字符串形式的旗帜'''
        try:
            # 清空历史记录
            if isNew:  # 切换旗帜时清空历史记录
                self.operation_history_deque.clear()
                self.operation_history_deque.append(str_banner)
                self.operation_redo_deque.clear()
            
            # 单旗帜表示
            self.pattern_len, splited = tools.StrBannerToList(str_banner)
            
            # 阻塞信号，避免不必要的触发
            self.ui.BannerColorComboBox.blockSignals(True)
            self.ui.BannerColorComboBox.setCurrentIndex(splited[0])
            self.ui.BannerColorComboBox.blockSignals(False)
            
            # 清空原有染色步骤 - 改进版本
            self._clearPatternLayout()
            
            # 添加新染色步骤
            for i in range(self.pattern_len):
                w = PatternSelector.PatternSelector(i)
                self.ui.PatternVLayout.addWidget(w)
                
                # 阻塞信号设置初始值
                w.blockSignals(True)
                if splited[2*i+1] < w.button_group.buttons().__len__():
                    w.button_group.button(splited[2*i+1]).setChecked(True)
                w.ui.ColorComboBox.setCurrentIndex(splited[2*i+2])
                w.blockSignals(False)
                w.show()  # 强制显示
                
                # 连接信号
                w.sequenceOperation.connect(self.OperatePattern)
                w.patternChanged.connect(self.ChangePattern)
                
            self.ui.scrollAreaWidgetContents.adjustSize()
            self.__bannerDisplay()
            
        except Exception as e:
            print(f"LoadBanner error: {e}")
            import traceback
            traceback.print_exc()

    def _clearPatternLayout(self):
        '''安全清空图案布局'''
        # 先断开所有信号连接
        for i in range(self.ui.PatternVLayout.count()):
            item = self.ui.PatternVLayout.itemAt(i)
            if item and item.widget():
                widget = item.widget()
                try:
                    # 断开所有可能的信号连接
                    widget.sequenceOperation.disconnect()
                    widget.patternChanged.disconnect()
                except:
                    pass  # 如果已经断开，忽略异常
        
        # 删除所有控件
        while self.ui.PatternVLayout.count():
            item = self.ui.PatternVLayout.takeAt(0)
            if item and item.widget():
                widget = item.widget()
                widget.setParent(None)
                widget.deleteLater()
        
        # 强制垃圾回收
        import gc
        gc.collect()

    def GetBanner(self, isStr=False):
        '''获取旗帜数据'''
        patterns_data = [self.ui.BannerColorComboBox.currentIndex()]
        for i in range(self.pattern_len):
            patterns_data.append(self.ui.PatternVLayout.itemAt(i).widget().button_group.checkedId())
            patterns_data.append(self.ui.PatternVLayout.itemAt(i).widget().ui.ColorComboBox.currentIndex())
        if isStr:
            return tools.ListToStrBanner(patterns_data)
        else:
            return patterns_data
        
    def Undo(self):
        '''撤销'''
        if len(self.operation_history_deque) > 1:
            b = self.operation_history_deque.pop()
            self.operation_redo_deque.append(b)
            self.LoadBanner(self.operation_history_deque[-1])

    def Redo(self):
        '''重做'''
        if len(self.operation_redo_deque) > 0:
            b = self.operation_redo_deque.pop()
            self.operation_history_deque.append(b)
            self.LoadBanner(b)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = SingleBannerDesigner()
    window.show()
    sys.exit(app.exec_())
