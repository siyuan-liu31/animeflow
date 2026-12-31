<p align="center">
  <img src="docs/brand/animeflow.svg" width="184" height="184" alt="AnimeFlow のロゴ。フィルムと四芒星を組み合わせた A">
</p>

<h1 align="center">AnimeFlow</h1>

<p align="center"><strong>アニメ編集、あらすじ解説、MV 制作</strong></p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a>
</p>

目的に応じて各スキルを個別に導入できます。

- [`$jianying-anime-edit`](skills/jianying-anime-edit/SKILL.zh-CN.md) は参考映像のカットと動きに合わせます。
- [`$anime-recap`](skills/anime-recap/SKILL.zh-CN.md) は新番組の紹介や複数シーズンの振り返りに、台本、原音、字幕を対応させます。
- [`$anime-news-daily`](skills/anime-news-daily/SKILL.zh-CN.md) はアニメの公式発表を確認し、日報の台本、字幕、動画の納品をまとめます。
- [`$douyin-publish`](skills/douyin-publish/SKILL.zh-CN.md) は抖音（Douyin）向けの縦横のカバー、チャプター、予約投稿とシリーズの順序を確認します。v0.9.0 の ZIP に含まれています。
- [`$anime-mv`](skills/anime-mv/SKILL.zh-CN.md) は手持ちの音源に映像の動きと歌詞の表示を合わせます。

**[AnimeFlow v0.9.0 の全5スキルをダウンロード](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/animeflow-0.9.0-skills.zip)** · [リリースノートとチェックサム](https://github.com/siyuan-liu31/animeflow/releases/tag/v0.9.0)

**v0.9.0 · MV の仕上げ。** [カットごとにフレームを選んで動きを拍に合わせ](skills/anime-mv/references/markers.md#native-frame-selection-and-interpolation)、[透過タイトルや歌詞](skills/anime-mv/references/finishing.md)を重ねられます。

**4つの編集スタイル。** [立体的なインパクト演出](skills/jianying-anime-edit/references/impact.md)では、打撃の瞬間を拍に合わせます。 視線を残す編集と動きの途中でつなぐ編集を比較し、参照動画の緩急を手持ちの素材に合わせます。補間前に元映像を確認できます。[編集ガイド](skills/jianying-anime-edit/references/edit.zh-CN.md) · [演出](skills/jianying-anime-edit/references/effects.zh-CN.md)

**[色調スタイルを保存して再利用](#色調スタイル)**

解凍後、`skills/` から必要なフォルダーを丸ごとプロジェクトの `.agents/skills/` にコピーし、Codex で新しいセッションを開きます。更新前にローカルの変更をバックアップしてください。

[字幕と時間の検証](docs/llm-wiki.md)には、展開した `shared/` と `skills/` を同じ階層に残してください。内蔵テキスト字幕の抽出には `ffmpeg` が必要です。

## 参考映像を使った編集例

**参考動画のリズムに合わせて手持ちの素材を編集。** 元の色のまま動きとタイミングを確認できます。

[インストール](#インストール) · [冒頭8秒を試す](#使用例) · [確認の流れ](#確認の流れ) · [ツールの設定（中国語）](skills/jianying-anime-edit/references/tools.zh-CN.md) · [更新履歴（中国語）](CHANGELOG.md)

![完成版から抜き出した3つの場面を横に並べた無音プレビュー](docs/showcase/showcase.webp)

*完成作『心动定格』から、異なる3つの場面を並べて再生しています。音声はありません。*

[同じ場面の元映像・2 倍・4K を比較できます。スロー再生、遮蔽時の残像、18 回分の処理時間も掲載しています。](https://github.com/siyuan-liu31/vcut-studio/tree/v0.7.1/docs/benchmarks/anime-4k)

## 確認の流れ

1. **ラフカットを確認。** 元の色のまま、表情、動き、音、カットの位置を確認します。
2. **承認後に仕上げ。** 元映像に戻り、色補正を一度だけ適用します。必要に応じて元の解像度で RIFE 4.26 による補間を行い、AnimeVideo V3 で 4K に拡大します。
3. **完成版を照合。** 字幕や効果を加え、動作や音のタイミングを承認版と比較します。

## インストール

必要なスキルだけ導入できます。指示と参考資料は英語と中国語で利用できます。構成の検討にはモデルは不要です。剪映を使う場合は別途ご用意ください。

### GitHub CLI で導入する

対象プロジェクトの Git リポジトリ内で実行します。`gh skill` に対応した GitHub CLI が必要です。

以下のコマンドでリポジトリの全スキルを導入できます。個別に導入するには `--all` を `anime-news-daily` などのスキル名に置き換えてください。同名のカスタムスキルがある場合は、別の Git プロジェクトでお試しください。

```sh
gh skill install siyuan-liu31/animeflow --all --agent codex --scope project
```

すべてのプロジェクトで使う場合は、`--scope project` を `--scope user` に変更します。GitHub CLI で導入したスキルは `gh skill update jianying-anime-edit` で更新できます。 旧版の固定を解除して更新するには `gh skill update jianying-anime-edit --unpin` を使います。この版を固定するには `--pin v0.9.0` を追加します。

### 手動で導入する

1. [スキル一式の ZIP](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/animeflow-0.9.0-skills.zip) · [SHA256SUMS](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/SHA256SUMS)
2. ZIP またはリポジトリソースから目的のスキルフォルダーを丸ごと、対象プロジェクトの `.agents/skills/` にコピーします。アニメニュース日報は `skills/anime-news-daily` を使います。
3. `.agents/skills/jianying-anime-edit/SKILL.md` があることを確認し、そのプロジェクトで Codex の新しいセッションを開きます。

## 色調スタイル

編集用スキルに加えて [VCut Studio v0.9.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.9.0) と FFmpeg を別途インストールし、vcut に PATH を通します。ref.mp4 は参照動画、shot.mp4 は未調整の素材です。基本機能にモデルは不要です。

```sh
vcut version
vcut deps color
vcut color style save Night --reference ref.mp4 --run
vcut color style list
vcut color preview shot.mp4 --style Night --output review.html --run
```

review.html で強度を比較し、承認した設定を JSON に保存します。初期状態のライブラリは空です。`vcut color style default Night --run` を実行すると、次回から参照元を省略したときに Night が適用されます。仕上げでは承認済みの JSON を `--grade` で指定します。

[導入とインポート](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/color.md#本机调色风格库) · [任意の CLIP と YOLOX](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/color.md#安装可选模型)

## ローカルでの 4K 仕上げ（任意）

[VCut Studio v0.9.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.9.0) · [モデルの導入](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/anime.md) · [コマンド例](skills/jianying-anime-edit/references/tools.zh-CN.md#用-vcut-精修到-4k)

VCut を PATH に追加し、まず既存モデルを確認します。スキルの ZIP にモデルは含まれません。最後の行で無音の 3D 素材の処理内容を確認し、実行時に `--run` を追加します。音声付きの入力には明示的に `--mute` を指定し、元の音声を編集用に残してください。

```sh
vcut version
vcut deps anime
vcut enhance input.mp4 output.mp4 --engine anime --style 3d
```

2D は `--style 2d` でモデル出力を 100% 使用します。3D と未指定時はモデル出力 70% と通常の拡大 30% を合成します。速度変化がある場合は `interpolate` の後に編集ソフトでフレームを選び、`upscale` を実行します。両方に `--engine anime` を付けます。 `vcut help interpolate` に `--curve` があれば、プレビューの CSV を元映像に適用して 4K で出力できます。編集時は等速で配置します。

> $jianying-anime-edit 承認したカットだけ 4K に仕上げてください。元のタイミング、音声、色調を維持し、比較映像と処理時間を見せてください。

## 使用例

ファイル名やフォルダー名は手元のものに置き換えてください。まずは短い区間で試せます。

> $jianying-anime-edit で参考動画を分析して、「素材」フォルダーから別々のキャラクターを選び、冒頭8秒を仮編集してください。短いカットと長いカットのリズムを保ち、人物が切り替わるときは目線と走る方向を合わせてください。元の色のままの字幕なしのラフカットとカット位置の一覧を見せて、私の承認を待ってください。

既存の編集を部分的に直す場合は、各バージョンのどこを残したいか伝えます。

> $jianying-anime-edit で第2版と第3版を比べてください。第2版のカメラワークを残し、振り向く動きはより滑らかな第3版を使ってください。変更は12〜16秒の区間だけに限定し、旧版を保存してください。それ以降のカットがビートからずれていないかも確認してください。

## ツールと動作条件

| 作業 | ツールと対象範囲 |
| --- | --- |
| カット分析、速度変化、トランジションの設計 | [スキルの手順](skills/jianying-anime-edit/SKILL.zh-CN.md)に沿って Codex が映像とカット位置を確認します。分析や書き出しの範囲はローカル環境のツールによって異なります。 |
| 素材の検索 | [inventory.py](skills/jianying-anime-edit/scripts/inventory.py) はフォルダーや CSV、TSV、JSON、JSONL の一覧を読み込みます。独自の列名にも対応しています。検索対象はパスと既存のタグです。人物や動作は映像で確認します。 |
| タイムラインの検証 | [timeline.py](skills/jianying-anime-edit/scripts/timeline.py) は確定したフレーム番号からカット表を作成し、対応する剪映の下書き ZIP と固定フレームレートの動画を検証できます。 |
| 剪映の下書き作成 | 剪映のプロジェクトには標準で VCut を使います。編集ソフト、レンダリングエンジン、素材ライブラリは同梱していません。 |
Python 3.10 以降を使用します。原画の照合には FFmpeg と ffprobe、動きの転用には VCut v0.7.1 以降とアニメ用 Python 環境が必要です。
両スクリプトは Python 3.10 以降の標準ライブラリを使います。メディア情報の取得と書き出した動画のタイムスタンプ検証には `ffprobe` も必要です。以下のテストには動画素材は不要です。

## テストとフィードバック

リポジトリのルートで実行します。独自の列名、同名ファイル、ファイルの欠落、分数フレームレート、カット位置のずれ、下書きの参照先の欠落を確認します。

```sh
python3 -m unittest discover -s tests -v
```

[Issue を作成](https://github.com/siyuan-liu31/animeflow/issues)する際は、フレームレート、対象区間、期待した結果と実際の挙動をお知らせください。架空のファイル名を使った最小限の例を添え、非公開の素材、ディレクトリ一覧、アカウント情報、下書き一式の投稿はお控えください。

## ライセンス

コードとスキルには [MIT ライセンス](LICENSE)が適用されます。無音プレビューは非商用の展示のみ許諾されており、MIT ライセンスの対象外です。編集には利用許諾のある素材をご用意ください。
