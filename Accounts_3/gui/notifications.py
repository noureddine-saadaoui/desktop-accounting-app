from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QLabel, QSystemTrayIcon, 
                           QMenu, QAction, QPushButton, QScrollArea)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt5.QtWidgets import QApplication, QStyle
from PyQt5.QtGui import QIcon
from sqlalchemy.orm import Session
from database.models import Product, Transaction, Customer, TransactionType
from datetime import datetime, timedelta

class NotificationSystem(QObject):
    notification_signal = pyqtSignal(str, str)  # العنوان والرسالة

    def __init__(self, engine):
        super().__init__()
        self.engine = engine
        self.setup_tray()
        self.start_monitoring()

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon()
        self.tray_icon.setIcon(QApplication.style().standardIcon(QStyle.SP_MessageBoxInformation))
        
        # إنشاء قائمة النظام
        tray_menu = QMenu()
        show_action = QAction("عرض التنبيهات", self)
        show_action.triggered.connect(self.show_notifications)
        quit_action = QAction("خروج", self)
        quit_action.triggered.connect(self.quit_app)
        
        tray_menu.addAction(show_action)
        tray_menu.addAction(quit_action)
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

        # ربط إشارة التنبيهات
        self.notification_signal.connect(self.show_notification)

    def start_monitoring(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_alerts)
        self.timer.start(300000)  # التحقق كل 5 دقائق
        self.check_alerts()  # التحقق الفوري عند البدء

    def check_alerts(self):
        with Session(self.engine) as session:
            # التحقق من المخزون المنخفض
            low_stock = session.query(Product).filter(
                Product.quantity <= Product.min_quantity
            ).all()
            
            for product in low_stock:
                self.notification_signal.emit(
                    "تنبيه المخزون",
                    f"المنتج {product.name} منخفض المخزون ({product.quantity} متبقي)"
                )

            # التحقق من المدفوعات المستحقة
            due_date = datetime.now() - timedelta(days=30)
            due_payments = session.query(Transaction).filter(
                Transaction.total_amount > Transaction.paid_amount,
                Transaction.date <= due_date
            ).all()
            
            for payment in due_payments:
                customer_name = payment.customer.name if payment.customer else "غير محدد"
                amount_due = payment.total_amount - payment.paid_amount
                self.notification_signal.emit(
                    "دفعة مستحقة",
                    f"دفعة مستحقة من {customer_name} - المبلغ: {amount_due:,.2f}"
                )

            # التحقق من صلاحية المنتجات (إذا كان هناك تاريخ صلاحية)
            if hasattr(Product, 'expiry_date'):
                expiring_soon = session.query(Product).filter(
                    Product.expiry_date <= datetime.now() + timedelta(days=30)
                ).all()
                
                for product in expiring_soon:
                    days_left = (product.expiry_date - datetime.now()).days
                    self.notification_signal.emit(
                        "تنبيه الصلاحية",
                        f"المنتج {product.name} سينتهي خلال {days_left} يوم"
                    )

    def show_notification(self, title, message):
        self.tray_icon.showMessage(
            title,
            message,
            QSystemTrayIcon.Information,
            5000  # عرض لمدة 5 ثواني
        )

    def show_notifications(self):
        self.notifications_window = NotificationsWindow(self.engine)
        self.notifications_window.show()

    def quit_app(self):
        self.timer.stop()
        QApplication.quit()

class NotificationsWindow(QWidget):
    def __init__(self, engine):
        super().__init__()
        self.engine = engine
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("التنبيهات")
        self.setMinimumSize(400, 600)
        self.setStyleSheet("""
            QWidget {
                background-color: white;
            }
            QLabel.notification {
                background-color: #F8F9FA;
                border: 1px solid #DEE2E6;
                border-radius: 5px;
                padding: 10px;
                margin: 5px;
            }
            QLabel.notification:hover {
                background-color: #E9ECEF;
            }
            QPushButton {
                background-color: #007BFF;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #0056B3;
            }
        """)
        
        layout = QVBoxLayout(self)
        
        # عنوان النافذة
        title = QLabel("التنبيهات والإشعارات")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        layout.addWidget(title)
        
        # منطقة التمرير للتنبيهات
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        self.notifications_layout = QVBoxLayout(scroll_content)
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        # زر تحديث التنبيهات
        refresh_btn = QPushButton("تحديث التنبيهات")
        refresh_btn.clicked.connect(self.load_notifications)
        layout.addWidget(refresh_btn)
        
        self.load_notifications()
        
    def load_notifications(self):
        # مسح التنبيهات القديمة
        for i in reversed(range(self.notifications_layout.count())):
            self.notifications_layout.itemAt(i).widget().deleteLater()
            
        with Session(self.engine) as session:
            # تحميل تنبيهات المخزون
            low_stock = session.query(Product).filter(
                Product.quantity <= Product.min_quantity
            ).all()
            
            for product in low_stock:
                self.add_notification(
                    "تنبيه المخزون",
                    f"المنتج {product.name} منخفض المخزون ({product.quantity} متبقي)",
                    "#FFF3CD"  # لون أصفر فاتح للتحذير
                )
            
            # تحميل تنبيهات المدفوعات المستحقة
            due_payments = session.query(Transaction).filter(
                Transaction.total_amount > Transaction.paid_amount,
                Transaction.date <= datetime.now() - timedelta(days=30)
            ).all()
            
            for payment in due_payments:
                customer_name = payment.customer.name if payment.customer else "غير محدد"
                amount_due = payment.total_amount - payment.paid_amount
                self.add_notification(
                    "دفعة مستحقة",
                    f"دفعة مستحقة من {customer_name} - المبلغ: {amount_due:,.2f}",
                    "#FFE5E5"  # لون أحمر فاتح للمدفوعات المتأخرة
                )
                
    def add_notification(self, title, message, bg_color):
        notification = QLabel(f"<b>{title}</b><br>{message}")
        notification.setProperty("class", "notification")
        notification.setStyleSheet(f"""
            QLabel.notification {{
                background-color: {bg_color};
                border: 1px solid #DEE2E6;
                border-radius: 5px;
                padding: 10px;
                margin: 5px;
            }}
        """)
        notification.setWordWrap(True)
        self.notifications_layout.addWidget(notification)