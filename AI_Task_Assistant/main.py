"""課題アシスタント（AI_Task_Assistant）エントリーポイント。

要件定義書・基本設計書・詳細設計書に基づく実装。
実行方法:
    cd AI_Task_Assistant
    pip install -r requirements.txt
    python main.py
"""

import os
import sys

# ui/services/models パッケージをインポートできるようにする
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.main_window import MainWindow  # noqa: E402


def main() -> None:
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
