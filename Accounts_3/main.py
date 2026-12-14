from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtCore import Qt
import sys
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from database.users import init_db
from gui.main_window import MainWindow

def main():
    try:
        app = QApplication(sys.argv)
        app.setLayoutDirection(Qt.RightToLeft)
        
        load_dotenv(Path(__file__).resolve().parent / ".env", override=False)

        # تهيئة قاعدة البيانات
        db_path = os.path.join(os.path.dirname(__file__), 'accounting.db')
        engine = create_engine(f'sqlite:///{db_path}', echo=False)
        
        # إنشاء جلسة قاعدة البيانات
        Session = scoped_session(sessionmaker(bind=engine))
        
        # إنشاء قاعدة البيانات إذا لم تكن موجودة
        if not os.path.exists(db_path):
            init_db(engine)
        
        # تطبيق الثيم العربي
        style_path = os.path.join(os.path.dirname(__file__), 'gui', 'style.qss')
        if os.path.exists(style_path):
            with open(style_path, 'r', encoding='utf-8') as style_file:
                app.setStyleSheet(style_file.read())
        else:
            raise FileNotFoundError(f"Style file not found: {style_path}")
        
        # إنشاء النافذة الرئيسية
        window = MainWindow(engine=engine)
        window.show()
        
        return app.exec_()
    except FileNotFoundError as fnf_error:
        QMessageBox.critical(None, "خطأ", f"ملف مفقود: {str(fnf_error)}")
        print(f"File not found: {fnf_error}")
        return 1
    except Exception as e:
        # Display an error message if an exception occurs
        QMessageBox.critical(None, "خطأ", f"حدث خطأ أثناء تشغيل البرنامج: {str(e)}")
        print(f"Error starting application: {e}")
        return 1
    finally:
        if 'Session' in locals():
            # Remove the database session
            Session.remove()

if __name__ == "__main__":
    # Execute the main function and exit the program
    sys.exit(main())