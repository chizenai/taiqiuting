import sys
import os
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QPushButton, QLineEdit, QComboBox, 
    QTableWidget, QTableWidgetItem, QMessageBox, QDialog, 
    QGroupBox, QSpinBox, QTabWidget, QHeaderView, QDateEdit,
    QFrame, QSplitter, QScrollArea, QCheckBox
)
from PyQt6.QtCore import Qt, QTimer, QDate, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QPalette

import database

class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("台球厅管理系统 - 登录")
        self.setFixedSize(450, 380)
        self.setStyleSheet(self.get_style())
        self.init_ui()
        self.user = None
        
    def get_style(self):
        return """
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
                font-size: 14px;
            }
            QLineEdit {
                padding: 12px 15px;
                min-height: 20px;
                border: 2px solid #ddd;
                border-radius: 8px;
                background-color: white;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #4a90d9;
                background-color: #f0f8ff;
            }
            QPushButton {
                padding: 15px;
                min-height: 20px;
                background-color: #4a90d9;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3a7bc8;
            }
            QPushButton:pressed {
                background-color: #2a5f9a;
            }
            QComboBox {
                padding: 12px 15px;
                min-height: 20px;
                border: 2px solid #ddd;
                border-radius: 8px;
                background-color: white;
                font-size: 14px;
            }
        """
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("台球厅管理系统")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Microsoft YaHei", 20, QFont.Weight.Bold))
        title.setStyleSheet("color: #4a90d9; margin-bottom: 20px;")
        layout.addWidget(title)
        
        username_layout = QVBoxLayout()
        username_label = QLabel("用户名:")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请输入用户名")
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_input)
        layout.addLayout(username_layout)
        
        password_layout = QVBoxLayout()
        password_label = QLabel("密码:")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("请输入密码")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        layout.addLayout(password_layout)
        
        login_btn = QPushButton("登录")
        login_btn.clicked.connect(self.login)
        layout.addWidget(login_btn)
        
        self.setLayout(layout)
        
    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, "提示", "请输入用户名和密码")
            return
        
        user = database.verify_user(username, password)
        if user:
            self.user = user
            self.accept()
        else:
            QMessageBox.warning(self, "错误", "用户名或密码错误")

class TableWidget(QWidget):
    clicked = pyqtSignal(dict)
    
    def __init__(self, table_data, parent=None):
        super().__init__(parent)
        self.table_data = table_data
        self.setFixedSize(130, 130)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(2)
        
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        table_number = QLabel(f"球台 {self.table_data['table_number']}")
        table_number.setAlignment(Qt.AlignmentFlag.AlignCenter)
        table_number.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        
        status_text = self.get_status_text()
        self.status_label = QLabel(status_text)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setFont(QFont("Microsoft YaHei", 10))
        
        self.time_label = QLabel("")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setFont(QFont("Microsoft YaHei", 9))
        
        layout.addWidget(table_number)
        layout.addWidget(self.status_label)
        layout.addWidget(self.time_label)
        
        self.setLayout(layout)
        self.update_style()
        
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.table_data)
        super().mousePressEvent(event)
        
    def get_status_text(self):
        if not self.table_data['is_enabled']:
            return "已禁用"
        elif self.table_data['status'] == 'in_use':
            return "使用中"
        else:
            return "空闲"
        
    def update_style(self):
        if not self.table_data['is_enabled']:
            self.setStyleSheet("""
                TableWidget {
                    background-color: #e74c3c;
                    border-radius: 15px;
                    border: 4px solid #c0392b;
                }
                QLabel {
                    color: #ffffff;
                    font-weight: bold;
                }
            """)
        elif self.table_data['status'] == 'in_use':
            self.setStyleSheet("""
                TableWidget {
                    background-color: #3498db;
                    border-radius: 15px;
                    border: 4px solid #2980b9;
                }
                QLabel {
                    color: #ffffff;
                    font-weight: bold;
                }
            """)
        else:
            self.setStyleSheet("""
                TableWidget {
                    background-color: #27ae60;
                    border-radius: 15px;
                    border: 4px solid #1e8449;
                }
                QLabel {
                    color: #ffffff;
                    font-weight: bold;
                }
            """)
            
    def update_data(self, table_data):
        self.table_data = table_data
        self.status_label.setText(self.get_status_text())
        self.update_style()
        
    def update_time(self, start_time_str):
        if start_time_str:
            start_time = datetime.fromisoformat(start_time_str)
            now = datetime.now()
            delta = now - start_time
            hours = int(delta.total_seconds() // 3600)
            minutes = int((delta.total_seconds() % 3600) // 60)
            self.time_label.setText(f"{hours:02d}:{minutes:02d}")
        else:
            self.time_label.setText("")

class OrderDialog(QDialog):
    def __init__(self, table_data, user, parent=None):
        super().__init__(parent)
        self.table_data = table_data
        self.user = user
        self.order = None
        self.is_manager = user['role'] == 'manager'
        
        if table_data.get('order_id'):
            self.order = database.get_order_by_id(table_data['order_id'])
        
        self.setWindowTitle(f"球台 {table_data['table_number']} - 管理")
        self.setMinimumSize(600, 500)
        self.setStyleSheet(self.get_style())
        self.init_ui()
        
    def get_style(self):
        return """
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
                font-size: 13px;
            }
            QPushButton {
                padding: 10px;
                background-color: #4a90d9;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #3a7bc8;
            }
            QPushButton:pressed {
                background-color: #2a5f9a;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
                gridline-color: #eee;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QHeaderView::section {
                background-color: #4a90d9;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
            QComboBox {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QSpinBox {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QGroupBox {
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
                color: #4a90d9;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QCheckBox {
                font-size: 13px;
            }
        """
    
    def init_ui(self):
        main_layout = QVBoxLayout()
        
        if not self.order:
            self.init_start_ui(main_layout)
        else:
            self.init_consume_ui(main_layout)
        
        self.setLayout(main_layout)
        
    def init_start_ui(self, layout):
        info_label = QLabel(f"球台 {self.table_data['table_number']} - 当前状态：空闲")
        info_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        info_label.setStyleSheet("color: #4a90d9;")
        layout.addWidget(info_label)
        
        member_group = QGroupBox("选择会员（可选）")
        member_layout = QHBoxLayout()
        
        member_label = QLabel("会员:")
        self.member_combo = QComboBox()
        self.member_combo.addItem("不使用会员", None)
        
        members = database.get_all_members()
        for member in members:
            self.member_combo.addItem(
                f"{member['name']} ({member['phone']}) - 余额: ¥{member['balance']:.2f}",
                member['id']
            )
        
        new_member_btn = QPushButton("新增会员")
        new_member_btn.clicked.connect(self.show_new_member_dialog)
        
        member_layout.addWidget(member_label)
        member_layout.addWidget(self.member_combo, 1)
        member_layout.addWidget(new_member_btn)
        member_group.setLayout(member_layout)
        layout.addWidget(member_group)
        
        action_group = QGroupBox("选择操作")
        action_layout = QVBoxLayout()
        
        immediate_btn = QPushButton("立即开台")
        immediate_btn.clicked.connect(self.start_immediate)
        immediate_btn.setMinimumHeight(50)
        immediate_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        
        timing_layout = QHBoxLayout()
        timing_label = QLabel("定时开台（小时）:")
        self.timing_spin = QSpinBox()
        self.timing_spin.setRange(1, 24)
        self.timing_spin.setValue(1)
        timing_btn = QPushButton("确认定时开台")
        timing_btn.clicked.connect(self.start_timing)
        
        timing_layout.addWidget(timing_label)
        timing_layout.addWidget(self.timing_spin)
        timing_layout.addWidget(timing_btn)
        
        action_layout.addWidget(immediate_btn)
        action_layout.addLayout(timing_layout)
        action_group.setLayout(action_layout)
        layout.addWidget(action_group)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.reject)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        layout.addWidget(close_btn)
        
    def init_consume_ui(self, layout):
        info_group = QGroupBox("订单信息")
        info_layout = QGridLayout()
        
        table_label = QLabel(f"球台号: {self.order['table_number']}")
        table_label.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        
        start_time = datetime.fromisoformat(self.order['start_time'])
        start_label = QLabel(f"开始时间: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        now = datetime.now()
        delta = now - start_time
        hours = int(delta.total_seconds() // 3600)
        minutes = int((delta.total_seconds() % 3600) // 60)
        duration_label = QLabel(f"已消费: {hours}小时{minutes}分钟")
        
        estimated_fee = database.calculate_table_fee(self.order['start_time'], None, 18.0)
        fee_label = QLabel(f"预估台费: ¥{estimated_fee:.2f}")
        fee_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
        
        info_layout.addWidget(table_label, 0, 0)
        info_layout.addWidget(start_label, 0, 1)
        info_layout.addWidget(duration_label, 1, 0)
        info_layout.addWidget(fee_label, 1, 1)
        
        if self.order['member_name']:
            member_label = QLabel(f"会员: {self.order['member_name']} ({self.order['member_phone']})")
            member_label.setStyleSheet("color: #27ae60;")
            info_layout.addWidget(member_label, 2, 0, 1, 2)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        product_group = QGroupBox("添加商品")
        product_layout = QHBoxLayout()
        
        product_label = QLabel("商品:")
        self.product_combo = QComboBox()
        
        products = database.get_all_products()
        self.product_combo.addItem("请选择商品", None)
        for product in products:
            if product['stock'] > 0:
                self.product_combo.addItem(
                    f"{product['name']} - ¥{product['price']:.2f} (库存:{product['stock']})",
                    product['id']
                )
        
        quantity_label = QLabel("数量:")
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 100)
        self.quantity_spin.setValue(1)
        
        add_btn = QPushButton("添加")
        add_btn.clicked.connect(self.add_product)
        
        product_layout.addWidget(product_label)
        product_layout.addWidget(self.product_combo, 1)
        product_layout.addWidget(quantity_label)
        product_layout.addWidget(self.quantity_spin)
        product_layout.addWidget(add_btn)
        product_group.setLayout(product_layout)
        layout.addWidget(product_group)
        
        order_products_group = QGroupBox("已点商品")
        order_products_layout = QVBoxLayout()
        
        self.order_products_table = QTableWidget()
        self.order_products_table.setColumnCount(4)
        self.order_products_table.setHorizontalHeaderLabels(["商品名称", "单价", "数量", "小计"])
        self.order_products_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.order_products_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.order_products_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        self.refresh_order_products()
        
        product_fee_label = QLabel(f"商品总费用: ¥{self.order['product_fee']:.2f}")
        product_fee_label.setStyleSheet("color: #e74c3c; font-weight: bold; font-size: 14px;")
        
        order_products_layout.addWidget(self.order_products_table)
        order_products_layout.addWidget(product_fee_label)
        order_products_group.setLayout(order_products_layout)
        layout.addWidget(order_products_group)
        
        checkout_group = QGroupBox("结账")
        checkout_layout = QVBoxLayout()
        
        total_label = QLabel(f"预估总费用: ¥{(estimated_fee + self.order['product_fee']):.2f}")
        total_label.setStyleSheet("color: #e74c3c; font-weight: bold; font-size: 16px;")
        
        self.use_member_balance = QCheckBox("使用会员余额支付")
        if self.order['member_id'] and self.order['member_balance'] >= (estimated_fee + self.order['product_fee']):
            self.use_member_balance.setChecked(True)
        
        btn_layout = QHBoxLayout()
        
        checkout_btn = QPushButton("立即结账")
        checkout_btn.clicked.connect(self.checkout)
        checkout_btn.setMinimumHeight(50)
        checkout_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        
        close_btn = QPushButton("返回")
        close_btn.clicked.connect(self.reject)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        
        btn_layout.addWidget(checkout_btn, 2)
        btn_layout.addWidget(close_btn, 1)
        
        checkout_layout.addWidget(total_label)
        if self.order['member_id']:
            checkout_layout.addWidget(self.use_member_balance)
        checkout_layout.addLayout(btn_layout)
        checkout_group.setLayout(checkout_layout)
        layout.addWidget(checkout_group)
        
    def refresh_order_products(self):
        order_products = database.get_order_products(self.order['id'])
        self.order_products_table.setRowCount(len(order_products))
        
        for row, product in enumerate(order_products):
            self.order_products_table.setItem(row, 0, QTableWidgetItem(product['product_name']))
            self.order_products_table.setItem(row, 1, QTableWidgetItem(f"¥{product['price']:.2f}"))
            self.order_products_table.setItem(row, 2, QTableWidgetItem(str(product['quantity'])))
            self.order_products_table.setItem(row, 3, QTableWidgetItem(f"¥{product['total']:.2f}"))
            
    def show_new_member_dialog(self):
        dialog = NewMemberDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            members = database.get_all_members()
            self.member_combo.clear()
            self.member_combo.addItem("不使用会员", None)
            for member in members:
                self.member_combo.addItem(
                    f"{member['name']} ({member['phone']}) - 余额: ¥{member['balance']:.2f}",
                    member['id']
                )
            self.member_combo.setCurrentIndex(self.member_combo.count() - 1)
            
    def start_immediate(self):
        member_id = self.member_combo.currentData()
        database.create_order(self.table_data['id'], member_id)
        QMessageBox.information(self, "成功", "开台成功！")
        self.accept()
        
    def start_timing(self):
        hours = self.timing_spin.value()
        member_id = self.member_combo.currentData()
        start_time = datetime.now().isoformat()
        database.create_order(self.table_data['id'], member_id, start_time)
        QMessageBox.information(self, "成功", f"定时开台成功！预定{hours}小时")
        self.accept()
        
    def add_product(self):
        product_id = self.product_combo.currentData()
        if not product_id:
            QMessageBox.warning(self, "提示", "请选择商品")
            return
        
        quantity = self.quantity_spin.value()
        
        if database.add_order_product(self.order['id'], product_id, quantity):
            self.order = database.get_order_by_id(self.order['id'])
            self.refresh_order_products()
            
            products = database.get_all_products()
            current_index = self.product_combo.currentIndex()
            self.product_combo.clear()
            self.product_combo.addItem("请选择商品", None)
            for product in products:
                if product['stock'] > 0:
                    self.product_combo.addItem(
                        f"{product['name']} - ¥{product['price']:.2f} (库存:{product['stock']})",
                        product['id']
                    )
            self.product_combo.setCurrentIndex(min(current_index, self.product_combo.count() - 1))
            
            QMessageBox.information(self, "成功", "商品添加成功！")
        else:
            QMessageBox.warning(self, "错误", "添加商品失败！")
            
    def checkout(self):
        use_balance = self.use_member_balance.isChecked() if hasattr(self, 'use_member_balance') else False
        
        if use_balance:
            order = database.get_order_by_id(self.order['id'])
            start_time = datetime.fromisoformat(order['start_time'])
            now = datetime.now()
            estimated_table_fee = database.calculate_table_fee(order['start_time'], None, 18.0)
            estimated_total = estimated_table_fee + order['product_fee']
            
            member = database.get_member_by_id(order['member_id'])
            if member['balance'] < estimated_total:
                QMessageBox.warning(self, "错误", f"会员余额不足！余额: ¥{member['balance']:.2f}, 需要: ¥{estimated_total:.2f}")
                return
        
        reply = QMessageBox.question(
            self, 
            "确认结账", 
            "确定要结账吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if database.close_order(self.order['id'], use_balance):
                QMessageBox.information(self, "成功", "结账成功！")
                self.accept()
            else:
                QMessageBox.warning(self, "错误", "结账失败！")

class NewMemberDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("新增会员")
        self.setFixedSize(420, 300)
        self.setStyleSheet("""
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
                font-size: 14px;
            }
            QLineEdit {
                padding: 14px 18px;
                min-height: 24px;
                border: 2px solid #ddd;
                border-radius: 8px;
                background-color: white;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #4a90d9;
                background-color: #f0f8ff;
            }
            QPushButton {
                padding: 12px;
                min-height: 20px;
                background-color: #4a90d9;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #3a7bc8;
            }
        """)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)
        
        name_layout = QHBoxLayout()
        name_label = QLabel("姓名:")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("请输入姓名")
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)
        
        phone_layout = QHBoxLayout()
        phone_label = QLabel("手机号:")
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("请输入手机号")
        phone_layout.addWidget(phone_label)
        phone_layout.addWidget(self.phone_input)
        layout.addLayout(phone_layout)
        
        btn_layout = QHBoxLayout()
        
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.save_member)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        
    def save_member(self):
        name = self.name_input.text().strip()
        phone = self.phone_input.text().strip()
        
        if not name or not phone:
            QMessageBox.warning(self, "提示", "请填写完整信息")
            return
        
        existing = database.get_member_by_phone(phone)
        if existing:
            QMessageBox.warning(self, "错误", "该手机号已存在会员")
            return
        
        database.create_member(name, phone, 0)
        QMessageBox.information(self, "成功", "会员创建成功！")
        self.accept()

class MemberRechargeDialog(QDialog):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("会员储值")
        self.setMinimumSize(500, 400)
        self.setStyleSheet(self.get_style())
        self.init_ui()
        
    def get_style(self):
        return """
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
                font-size: 13px;
            }
            QPushButton {
                padding: 10px;
                background-color: #4a90d9;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #3a7bc8;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
            }
            QHeaderView::section {
                background-color: #4a90d9;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
            QComboBox {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QSpinBox {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QGroupBox {
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
                color: #4a90d9;
            }
        """
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        recharge_group = QGroupBox("储值操作")
        recharge_layout = QGridLayout()
        
        member_label = QLabel("选择会员:")
        self.member_combo = QComboBox()
        self.refresh_members()
        
        amount_label = QLabel("储值金额:")
        self.amount_spin = QSpinBox()
        self.amount_spin.setRange(1, 10000)
        self.amount_spin.setValue(100)
        self.amount_spin.setSingleStep(100)
        self.amount_spin.setPrefix("¥ ")
        
        recharge_btn = QPushButton("确认储值")
        recharge_btn.clicked.connect(self.recharge)
        recharge_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        
        new_member_btn = QPushButton("新增会员")
        new_member_btn.clicked.connect(self.show_new_member)
        
        recharge_layout.addWidget(member_label, 0, 0)
        recharge_layout.addWidget(self.member_combo, 0, 1, 1, 2)
        recharge_layout.addWidget(new_member_btn, 0, 3)
        recharge_layout.addWidget(amount_label, 1, 0)
        recharge_layout.addWidget(self.amount_spin, 1, 1)
        recharge_layout.addWidget(recharge_btn, 1, 2, 1, 2)
        recharge_group.setLayout(recharge_layout)
        layout.addWidget(recharge_group)
        
        member_group = QGroupBox("会员列表")
        member_layout = QVBoxLayout()
        
        self.member_table = QTableWidget()
        self.member_table.setColumnCount(4)
        self.member_table.setHorizontalHeaderLabels(["ID", "姓名", "手机号", "余额"])
        self.member_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.member_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.member_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        self.refresh_member_table()
        
        member_layout.addWidget(self.member_table)
        member_group.setLayout(member_layout)
        layout.addWidget(member_group)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
        
    def refresh_members(self):
        self.member_combo.clear()
        members = database.get_all_members()
        for member in members:
            self.member_combo.addItem(
                f"{member['name']} ({member['phone']}) - 余额: ¥{member['balance']:.2f}",
                member['id']
            )
            
    def refresh_member_table(self):
        members = database.get_all_members()
        self.member_table.setRowCount(len(members))
        
        for row, member in enumerate(members):
            self.member_table.setItem(row, 0, QTableWidgetItem(str(member['id'])))
            self.member_table.setItem(row, 1, QTableWidgetItem(member['name']))
            self.member_table.setItem(row, 2, QTableWidgetItem(member['phone']))
            balance_item = QTableWidgetItem(f"¥{member['balance']:.2f}")
            balance_item.setForeground(QColor("#27ae60"))
            self.member_table.setItem(row, 3, balance_item)
            
    def show_new_member(self):
        dialog = NewMemberDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_members()
            self.refresh_member_table()
            
    def recharge(self):
        member_id = self.member_combo.currentData()
        if not member_id:
            QMessageBox.warning(self, "提示", "请选择会员")
            return
        
        amount = self.amount_spin.value()
        
        database.update_member_balance(member_id, amount)
        database.add_recharge_record(member_id, amount, self.user['id'])
        
        self.refresh_members()
        self.refresh_member_table()
        
        QMessageBox.information(self, "成功", f"储值成功！充值金额: ¥{amount:.2f}")

class InventoryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("商品库存管理")
        self.setMinimumSize(600, 500)
        self.setStyleSheet(self.get_style())
        self.init_ui()
        
    def get_style(self):
        return """
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
                font-size: 13px;
            }
            QPushButton {
                padding: 10px;
                background-color: #4a90d9;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #3a7bc8;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
            }
            QHeaderView::section {
                background-color: #4a90d9;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
            QLineEdit {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QComboBox {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QSpinBox {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QDoubleSpinBox {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QGroupBox {
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
                color: #4a90d9;
            }
        """
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        add_group = QGroupBox("添加新商品")
        add_layout = QGridLayout()
        
        name_label = QLabel("商品名称:")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("请输入商品名称")
        
        price_label = QLabel("单价:")
        self.price_spin = QSpinBox()
        self.price_spin.setRange(1, 1000)
        self.price_spin.setPrefix("¥ ")
        
        stock_label = QLabel("初始库存:")
        self.stock_spin = QSpinBox()
        self.stock_spin.setRange(0, 1000)
        self.stock_spin.setValue(0)
        
        category_label = QLabel("分类:")
        self.category_combo = QComboBox()
        self.category_combo.addItems(["饮料", "零食", "其他"])
        
        add_btn = QPushButton("添加商品")
        add_btn.clicked.connect(self.add_product)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        
        add_layout.addWidget(name_label, 0, 0)
        add_layout.addWidget(self.name_input, 0, 1)
        add_layout.addWidget(price_label, 0, 2)
        add_layout.addWidget(self.price_spin, 0, 3)
        add_layout.addWidget(stock_label, 1, 0)
        add_layout.addWidget(self.stock_spin, 1, 1)
        add_layout.addWidget(category_label, 1, 2)
        add_layout.addWidget(self.category_combo, 1, 3)
        add_layout.addWidget(add_btn, 2, 0, 1, 4)
        add_group.setLayout(add_layout)
        layout.addWidget(add_group)
        
        stock_group = QGroupBox("库存管理")
        stock_layout = QGridLayout()
        
        product_label = QLabel("选择商品:")
        self.product_combo = QComboBox()
        self.refresh_products()
        
        add_stock_label = QLabel("增加库存:")
        self.add_stock_spin = QSpinBox()
        self.add_stock_spin.setRange(1, 1000)
        
        add_stock_btn = QPushButton("补充库存")
        add_stock_btn.clicked.connect(self.add_stock)
        
        stock_layout.addWidget(product_label, 0, 0)
        stock_layout.addWidget(self.product_combo, 0, 1)
        stock_layout.addWidget(add_stock_label, 0, 2)
        stock_layout.addWidget(self.add_stock_spin, 0, 3)
        stock_layout.addWidget(add_stock_btn, 0, 4)
        stock_group.setLayout(stock_layout)
        layout.addWidget(stock_group)
        
        list_group = QGroupBox("商品列表")
        list_layout = QVBoxLayout()
        
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(5)
        self.product_table.setHorizontalHeaderLabels(["ID", "商品名称", "分类", "单价", "库存"])
        self.product_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.product_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.product_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        self.refresh_product_table()
        
        list_layout.addWidget(self.product_table)
        list_group.setLayout(list_layout)
        layout.addWidget(list_group)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
        
    def refresh_products(self):
        self.product_combo.clear()
        products = database.get_all_products()
        for product in products:
            self.product_combo.addItem(
                f"{product['name']} - ¥{product['price']:.2f} (库存:{product['stock']})",
                product['id']
            )
            
    def refresh_product_table(self):
        products = database.get_all_products()
        self.product_table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            self.product_table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
            self.product_table.setItem(row, 1, QTableWidgetItem(product['name']))
            self.product_table.setItem(row, 2, QTableWidgetItem(product['category'] or "其他"))
            self.product_table.setItem(row, 3, QTableWidgetItem(f"¥{product['price']:.2f}"))
            
            stock_item = QTableWidgetItem(str(product['stock']))
            if product['stock'] < 10:
                stock_item.setForeground(QColor("#e74c3c"))
            elif product['stock'] < 30:
                stock_item.setForeground(QColor("#f39c12"))
            else:
                stock_item.setForeground(QColor("#27ae60"))
            self.product_table.setItem(row, 4, stock_item)
            
    def add_product(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "提示", "请输入商品名称")
            return
        
        price = self.price_spin.value()
        stock = self.stock_spin.value()
        category = self.category_combo.currentText()
        
        database.add_product(name, price, stock, category)
        
        self.name_input.clear()
        self.refresh_products()
        self.refresh_product_table()
        
        QMessageBox.information(self, "成功", "商品添加成功！")
        
    def add_stock(self):
        product_id = self.product_combo.currentData()
        if not product_id:
            QMessageBox.warning(self, "提示", "请选择商品")
            return
        
        quantity = self.add_stock_spin.value()
        database.update_product_stock(product_id, quantity)
        
        self.refresh_products()
        self.refresh_product_table()
        
        QMessageBox.information(self, "成功", f"库存补充成功！增加: {quantity} 件")

class TableManagementDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("球台管理")
        self.setMinimumSize(500, 400)
        self.setStyleSheet(self.get_style())
        self.init_ui()
        
    def get_style(self):
        return """
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
                font-size: 13px;
            }
            QPushButton {
                padding: 10px;
                background-color: #4a90d9;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #3a7bc8;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
            }
            QHeaderView::section {
                background-color: #4a90d9;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
            QGroupBox {
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
                color: #4a90d9;
            }
        """
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        info_group = QGroupBox("球台列表")
        info_layout = QVBoxLayout()
        
        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(4)
        self.table_widget.setHorizontalHeaderLabels(["球台号", "状态", "启用状态", "操作"])
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_widget.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_widget.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        self.refresh_table()
        
        info_layout.addWidget(self.table_widget)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
        
    def refresh_table(self):
        tables = database.get_all_tables()
        self.table_widget.setRowCount(len(tables))
        
        for row, table in enumerate(tables):
            self.table_widget.setItem(row, 0, QTableWidgetItem(str(table['table_number'])))
            
            status_text = "使用中" if table['status'] == 'in_use' else "空闲"
            status_item = QTableWidgetItem(status_text)
            if table['status'] == 'in_use':
                status_item.setForeground(QColor("#e74c3c"))
            else:
                status_item.setForeground(QColor("#27ae60"))
            self.table_widget.setItem(row, 1, status_item)
            
            enabled_text = "已启用" if table['is_enabled'] else "已禁用"
            enabled_item = QTableWidgetItem(enabled_text)
            if table['is_enabled']:
                enabled_item.setForeground(QColor("#27ae60"))
            else:
                enabled_item.setForeground(QColor("#95a5a6"))
            self.table_widget.setItem(row, 2, enabled_item)
            
            if table['status'] == 'in_use':
                btn_text = "使用中"
                btn = QPushButton(btn_text)
                btn.setEnabled(False)
            else:
                if table['is_enabled']:
                    btn_text = "禁用"
                    btn = QPushButton(btn_text)
                    btn.setStyleSheet("""
                        QPushButton {
                            background-color: #e74c3c;
                        }
                        QPushButton:hover {
                            background-color: #c0392b;
                        }
                    """)
                    btn.clicked.connect(lambda checked, t=table: self.toggle_table(t['id'], False))
                else:
                    btn_text = "启用"
                    btn = QPushButton(btn_text)
                    btn.setStyleSheet("""
                        QPushButton {
                            background-color: #27ae60;
                        }
                        QPushButton:hover {
                            background-color: #219a52;
                        }
                    """)
                    btn.clicked.connect(lambda checked, t=table: self.toggle_table(t['id'], True))
            
            self.table_widget.setCellWidget(row, 3, btn)
            
    def toggle_table(self, table_id, is_enabled):
        database.update_table_status(table_id, is_enabled)
        self.refresh_table()
        
        status = "启用" if is_enabled else "禁用"
        QMessageBox.information(self, "成功", f"球台{status}成功！")

class ReportDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("数据报表")
        self.setMinimumSize(700, 500)
        self.setStyleSheet(self.get_style())
        self.init_ui()
        
    def get_style(self):
        return """
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
                font-size: 13px;
            }
            QPushButton {
                padding: 10px;
                background-color: #4a90d9;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #3a7bc8;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
            }
            QHeaderView::section {
                background-color: #4a90d9;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
            QDateEdit {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QGroupBox {
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
                color: #4a90d9;
            }
            QTabWidget::pane {
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            QTabBar::tab {
                background-color: #e0e0e0;
                border: 1px solid #ddd;
                border-bottom: none;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                padding: 8px 20px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #4a90d9;
                color: white;
            }
        """
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        filter_group = QGroupBox("日期筛选")
        filter_layout = QHBoxLayout()
        
        start_label = QLabel("开始日期:")
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate().addDays(-7))
        self.start_date.setCalendarPopup(True)
        
        end_label = QLabel("结束日期:")
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate())
        self.end_date.setCalendarPopup(True)
        
        query_btn = QPushButton("查询")
        query_btn.clicked.connect(self.query_report)
        
        filter_layout.addWidget(start_label)
        filter_layout.addWidget(self.start_date)
        filter_layout.addWidget(end_label)
        filter_layout.addWidget(self.end_date)
        filter_layout.addWidget(query_btn)
        filter_group.setLayout(filter_layout)
        layout.addWidget(filter_group)
        
        tab_widget = QTabWidget()
        
        summary_widget = QWidget()
        summary_layout = QVBoxLayout()
        
        self.summary_table = QTableWidget()
        self.summary_table.setColumnCount(4)
        self.summary_table.setHorizontalHeaderLabels(["总订单数", "台费收入", "商品收入", "总收入"])
        self.summary_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.summary_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.summary_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        summary_layout.addWidget(self.summary_table)
        summary_widget.setLayout(summary_layout)
        tab_widget.addTab(summary_widget, "销售汇总")
        
        product_widget = QWidget()
        product_layout = QVBoxLayout()
        
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(4)
        self.product_table.setHorizontalHeaderLabels(["排名", "商品名称", "销售数量", "销售金额"])
        self.product_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.product_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.product_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        product_layout.addWidget(self.product_table)
        product_widget.setLayout(product_layout)
        tab_widget.addTab(product_widget, "畅销商品")
        
        layout.addWidget(tab_widget)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
        
        self.query_report()
        
    def query_report(self):
        start_date = self.start_date.date().toString("yyyy-MM-dd")
        end_date = self.end_date.date().toString("yyyy-MM-dd")
        
        report = database.get_sales_report(start_date, end_date)
        
        self.summary_table.setRowCount(1)
        self.summary_table.setItem(0, 0, QTableWidgetItem(str(report['total_orders'] or 0)))
        self.summary_table.setItem(0, 1, QTableWidgetItem(f"¥{report['total_table_fee'] or 0:.2f}"))
        self.summary_table.setItem(0, 2, QTableWidgetItem(f"¥{report['total_product_fee'] or 0:.2f}"))
        
        total_item = QTableWidgetItem(f"¥{report['total_income'] or 0:.2f}")
        total_item.setForeground(QColor("#27ae60"))
        self.summary_table.setItem(0, 3, total_item)
        
        popular_products = database.get_popular_products(start_date, end_date, 20)
        self.product_table.setRowCount(len(popular_products))
        
        for row, product in enumerate(popular_products):
            self.product_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            self.product_table.setItem(row, 1, QTableWidgetItem(product['name']))
            self.product_table.setItem(row, 2, QTableWidgetItem(str(product['total_quantity'])))
            
            amount_item = QTableWidgetItem(f"¥{product['total_amount']:.2f}")
            amount_item.setForeground(QColor("#27ae60"))
            self.product_table.setItem(row, 3, amount_item)

class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.is_manager = user['role'] == 'manager'
        self.table_widgets = []
        
        self.setWindowTitle(f"台球厅管理系统 - {user['username']} ({'店长' if self.is_manager else '店员'})")
        self.setMinimumSize(900, 700)
        self.setStyleSheet(self.get_style())
        
        self.init_ui()
        self.start_timer()
        
    def get_style(self):
        return """
            QMainWindow {
                background-color: #ecf0f1;
            }
            QWidget {
                font-family: "Microsoft YaHei";
            }
            QPushButton {
                padding: 12px;
                background-color: #4a90d9;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3a7bc8;
            }
            QPushButton:pressed {
                background-color: #2a5f9a;
            }
            QLabel {
                color: #333;
            }
            QGroupBox {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
                color: #4a90d9;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """
    
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title = QLabel("台球厅管理系统")
        title.setFont(QFont("Microsoft YaHei", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: #4a90d9;")
        
        user_label = QLabel(f"当前用户: {self.user['username']} ({'店长' if self.is_manager else '店员'})")
        user_label.setStyleSheet("color: #7f8c8d; font-size: 14px;")
        
        logout_btn = QPushButton("退出登录")
        logout_btn.clicked.connect(self.logout)
        logout_btn.setMaximumWidth(100)
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(user_label)
        header_layout.addWidget(logout_btn)
        
        main_layout.addWidget(header)
        
        if self.is_manager:
            func_group = QGroupBox("功能菜单")
            func_layout = QHBoxLayout()
            
            member_btn = QPushButton("会员储值")
            member_btn.clicked.connect(self.show_member_recharge)
            member_btn.setMinimumHeight(50)
            member_btn.setStyleSheet("""
                QPushButton {
                    background-color: #9b59b6;
                }
                QPushButton:hover {
                    background-color: #8e44ad;
                }
            """)
            
            report_btn = QPushButton("数据报表")
            report_btn.clicked.connect(self.show_report)
            report_btn.setMinimumHeight(50)
            report_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e67e22;
                }
                QPushButton:hover {
                    background-color: #d35400;
                }
            """)
            
            inventory_btn = QPushButton("商品库存")
            inventory_btn.clicked.connect(self.show_inventory)
            inventory_btn.setMinimumHeight(50)
            inventory_btn.setStyleSheet("""
                QPushButton {
                    background-color: #1abc9c;
                }
                QPushButton:hover {
                    background-color: #16a085;
                }
            """)
            
            table_manage_btn = QPushButton("球台管理")
            table_manage_btn.clicked.connect(self.show_table_management)
            table_manage_btn.setMinimumHeight(50)
            table_manage_btn.setStyleSheet("""
                QPushButton {
                    background-color: #34495e;
                }
                QPushButton:hover {
                    background-color: #2c3e50;
                }
            """)
            
            func_layout.addWidget(member_btn)
            func_layout.addWidget(report_btn)
            func_layout.addWidget(inventory_btn)
            func_layout.addWidget(table_manage_btn)
            func_group.setLayout(func_layout)
            
            main_layout.addWidget(func_group)
        
        tables_group = QGroupBox("球台状态 (点击球台进行操作)")
        tables_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #4a90d9;
            }
        """)
        
        self.tables_layout = QGridLayout()
        self.tables_layout.setSpacing(20)
        self.tables_layout.setContentsMargins(20, 20, 20, 20)
        
        self.refresh_tables()
        
        tables_group.setLayout(self.tables_layout)
        main_layout.addWidget(tables_group)
        
        legend_group = QGroupBox("图例说明")
        legend_layout = QHBoxLayout()
        
        free_label = QLabel("■ 空闲")
        free_label.setStyleSheet("color: #27ae60; font-weight: bold; font-size: 14px;")
        
        in_use_label = QLabel("■ 使用中")
        in_use_label.setStyleSheet("color: #3498db; font-weight: bold; font-size: 14px;")
        
        disabled_label = QLabel("■ 已禁用")
        disabled_label.setStyleSheet("color: #e74c3c; font-weight: bold; font-size: 14px;")
        
        legend_layout.addStretch()
        legend_layout.addWidget(free_label)
        legend_layout.addSpacing(30)
        legend_layout.addWidget(in_use_label)
        legend_layout.addSpacing(30)
        legend_layout.addWidget(disabled_label)
        legend_layout.addStretch()
        
        legend_group.setLayout(legend_layout)
        main_layout.addWidget(legend_group)
        
    def refresh_tables(self):
        for i in reversed(range(self.tables_layout.count())):
            item = self.tables_layout.takeAt(i)
            if item.widget():
                item.widget().deleteLater()
        
        self.table_widgets = []
        tables = database.get_all_tables()
        
        for i, table in enumerate(tables):
            table_widget = TableWidget(table)
            table_widget.clicked.connect(self.table_clicked)
            row = i // 5
            col = i % 5
            self.tables_layout.addWidget(table_widget, row, col)
            self.table_widgets.append(table_widget)
            
    def table_clicked(self, table_data):
        if not table_data['is_enabled']:
            QMessageBox.warning(self, "提示", "该球台已禁用")
            return
        
        if table_data['status'] == 'in_use':
            order = database.get_order_by_id(table_data['order_id'])
            if order:
                table_data = {**table_data, **order}
        
        dialog = OrderDialog(table_data, self.user, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_tables()
            
    def show_member_recharge(self):
        dialog = MemberRechargeDialog(self.user, self)
        dialog.exec()
        
    def show_report(self):
        dialog = ReportDialog(self)
        dialog.exec()
        
    def show_inventory(self):
        dialog = InventoryDialog(self)
        dialog.exec()
        
    def show_table_management(self):
        dialog = TableManagementDialog(self)
        dialog.exec()
        
        tables_layout = self.centralWidget().layout().itemAt(3 if self.is_manager else 2).widget().layout()
        self.refresh_tables(tables_layout)
        
    def start_timer(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
        
    def update_time(self):
        tables = database.get_all_tables()
        for i, table in enumerate(tables):
            if i < len(self.table_widgets):
                self.table_widgets[i].update_data(table)
                if table.get('start_time'):
                    self.table_widgets[i].update_time(table['start_time'])
                    
    def logout(self):
        reply = QMessageBox.question(
            self,
            "确认退出",
            "确定要退出登录吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.timer.stop()
            self.close()
            
            login_window = LoginWindow()
            if login_window.exec() == QDialog.DialogCode.Accepted:
                self.main_window = MainWindow(login_window.user)
                self.main_window.show()

def main():
    if not os.path.exists(DB_PATH):
        database.init_database()
    else:
        database.init_database()
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(236, 240, 241))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(51, 51, 51))
    palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
    palette.setColor(QPalette.ColorRole.Text, QColor(51, 51, 51))
    palette.setColor(QPalette.ColorRole.Button, QColor(245, 245, 245))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(51, 51, 51))
    app.setPalette(palette)
    
    login_window = LoginWindow()
    if login_window.exec() == QDialog.DialogCode.Accepted:
        main_window = MainWindow(login_window.user)
        main_window.show()
        sys.exit(app.exec())
    else:
        sys.exit(0)

if __name__ == '__main__':
    from database import DB_PATH
    main()
