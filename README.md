# xrandr GUI

![Screenshot](https://github.com/watanabekiyokazu/xrandr-gui/blob/72b1591051fdd6b0e4bd697b51007037bc0c61ad/images/Screenshot.png)

xrandrコマンドのグラフィカルフロントエンドアプリケーションです。ディスプレイの明るさや色温度を簡単に調整でき、設定をプロファイルとして保存・読み込みできます。

## 機能

- **ディスプレイ選択**: 接続されているディスプレイの一覧から選択可能
- **明るさ調整**: 0.1〜2.0の範囲でディスプレイの明るさを調整
- **色温度調整**: RGB各チャンネルのガンマ値を個別に調整
- **プリセット**: Warm (3000K)、Neutral (6500K)、Cool (9000K)のプリセット
- **プロファイル管理**: 設定を名前付きプロファイルとして保存・読み込み
- **インポート/エクスポート**: プロファイルをJSONファイルとしてバックアップ・共有

## 必要な環境

- Python 3.6以上
- xrandr コマンド（通常はLinuxに標準でインストールされています）
- tkinter（Pythonの標準ライブラリ）

## インストール

### 依存パッケージの確認

```bash
# xrandrがインストールされているか確認
which xrandr

# Ubuntuの場合、必要に応じてインストール
sudo apt install x11-xserver-utils

# tkinterの確認（通常はPythonに含まれています）
python3 -c "import tkinter"
```

### アプリケーションの実行

```bash
# 実行権限を付与
chmod +x xrandr_gui.py

# アプリケーションを起動
./xrandr_gui.py

# または
python3 xrandr_gui.py
```

## 使い方

### 基本的な使い方

1. アプリケーションを起動すると、接続されているディスプレイが自動的に検出されます
2. 調整したいディスプレイをドロップダウンメニューから選択
3. スライダーで明るさや色温度（RGB）を調整
4. 「Apply Settings」ボタンをクリックして設定を適用

### プリセットの使用

- **Warm (3000K)**: 暖かみのある色温度（赤みがかった色）
- **Neutral (6500K)**: 標準的な色温度（自然な色）
- **Cool (9000K)**: 冷たい色温度（青みがかった色）

プリセットボタンをクリックすると、すぐに対応する色温度の設定が適用されます。

### プロファイルの保存

1. 好みの設定に調整
2. 「Profile Name」欄に名前を入力（例: "Night Mode", "Daytime"）
3. 「Save Profile」ボタンをクリック
4. 設定が保存され、リストに表示されます

### プロファイルの読み込み

1. リストから読み込みたいプロファイルを選択
2. 「Load Profile」ボタンをクリック
3. 設定が読み込まれるので、「Apply Settings」で適用

### プロファイルのエクスポート/インポート

- **Export**: プロファイルをJSONファイルとして保存（バックアップや共有に便利）
- **Import**: 保存されたJSONファイルからプロファイルを読み込み

## 設定ファイルの保存場所

プロファイルは以下の場所に保存されます:
```
~/.config/xrandr-gui/profiles.json
```

## トラブルシューティング

### xrandrコマンドが見つからない

```bash
# Ubuntu/Debian
sudo apt install x11-xserver-utils

# Fedora/RHEL
sudo dnf install xorg-x11-server-utils

# Arch Linux
sudo pacman -S xorg-xrandr
```

### 設定が適用されない

- ディスプレイが正しく選択されているか確認してください
- 「Refresh」ボタンをクリックしてディスプレイリストを更新してください
- xrandrコマンドが正しく動作するか、ターミナルで `xrandr --query` を実行して確認してください

### tkinterが見つからない

```bash
# Ubuntu/Debian
sudo apt install python3-tk

# Fedora/RHEL
sudo dnf install python3-tkinter

# Arch Linux
sudo pacman -S tk
```

### 位置や解像度は？

arandr を使って下さい。

## ライセンス

このプロジェクトはパブリックドメインです。

## 注意事項

- 明るさの設定は物理的なハードウェアの明るさではなく、ソフトウェアによる調整です
- 極端な設定は画面を見づらくする可能性があるので注意してください
- システム起動時に自動適用する場合は、スタートアップスクリプトに追加する必要があります
