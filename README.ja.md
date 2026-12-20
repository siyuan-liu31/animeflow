# AnimeFlow · アニメ編集、あらすじ解説、MV 制作

[简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

目的に応じて各スキルを個別に導入できます。

- [`$jianying-anime-edit`](skills/jianying-anime-edit/SKILL.md) は参考映像のカットと動きに合わせます。
- [`$anime-recap`](skills/anime-recap/SKILL.md) は新番組の紹介や複数シーズンの振り返りに、台本、原音、字幕を対応させます。
- [`$anime-mv`](skills/anime-mv/SKILL.md) は手持ちの音源に映像の動きと歌詞の表示を合わせます。

**[AnimeFlow v0.2.0 の全3スキルをダウンロード](https://github.com/siyuan-liu31/animeflow/releases/download/v0.2.0/animeflow-0.2.0-skills.zip)** · [リリースノートとチェックサム](https://github.com/siyuan-liu31/animeflow/releases/tag/v0.2.0)

解凍後、`skills/` から必要なフォルダーを丸ごとプロジェクトの `.agents/skills/` にコピーし、Codex で新しいセッションを開きます。更新前にローカルの変更をバックアップしてください。

[字幕と時間の検証](docs/llm-wiki.md)には、展開した `shared/` と `skills/` を同じ階層に残してください。内蔵テキスト字幕の抽出には `ffmpeg` が必要です。

## 参考映像を使った編集例

**参考動画のリズムに合わせて、手持ちの素材を編集。** Codex がカットの位置を調べ、動きのつながるショットを選びます。最初のラフカットからフィルターとカラーグレーディングを反映するので、色味とテンポを一緒に確認できます。

[インストール](#インストール) · [冒頭8秒を試す](#使用例) · [確認の流れ](#確認の流れ) · [ツールの設定（中国語）](skills/jianying-anime-edit/references/tools.md) · [更新履歴（中国語）](CHANGELOG.md)

![完成版から抜き出した3つの場面を横に並べた無音プレビュー](docs/showcase/showcase.webp)

*完成作『心动定格』から、異なる3つの場面を並べて再生しています。音声はありません。*

**仕上げでどこまで変わる？** [VCut Studio の比較映像](https://github.com/siyuan-liu31/vcut-studio/blob/main/README.ja.md#画質の比較)で、振り向く動きや目元の線を見比べられます。タグやスクリーンショットで手元の映像を探すには、[VCut をインストール](https://github.com/siyuan-liu31/vcut-studio/blob/main/README.ja.md#ソースからビルド)して素材フォルダーを索引化してください。

## 確認の流れ

1. **ラフカットを確認。** 登場人物、カットの順番、音、ビートと映像のタイミング、緩急、フィルター、色味を確認します。修正を依頼すると、新しいラフカットが届きます。
2. **承認後にショットごとに仕上げ。** 採用した元映像のうち、フィルター、色調補正、字幕、エフェクトを加える前の素材を使います。両方の処理が必要な場合は、SVFI でフレームを補間し、承認済みの速度カーブに沿ってフレームを選んでから、Topaz でアップスケールします。
3. **完成版を照合。** 処理したショットをタイムラインに戻し、承認済みのフィルターと色調を再適用して、字幕やエフェクトを加えます。ラフカットと比較し、動きのタイミング、カット位置、音ずれを確認します。

## インストール

スキル単体で導入できます。剪映（Jianying）、SVFI、Topaz は必要に応じて別途ご用意ください。スキル本体の指示と参考資料は中国語です。

### GitHub CLI で導入する

対象プロジェクトの Git リポジトリ内で実行します。`gh skill` に対応した GitHub CLI が必要です。

以下のコマンドで3つすべてを導入できます。個別に導入するには `--all` を `jianying-anime-edit`、`anime-recap`、`anime-mv` のいずれかに置き換えてください。

```sh
gh skill install siyuan-liu31/animeflow --all --agent codex --scope project
```

すべてのプロジェクトで使う場合は、`--scope project` を `--scope user` に変更します。GitHub CLI で導入したスキルは `gh skill update jianying-anime-edit` で更新できます。

### 手動で導入する

1. [ソースコードの ZIP](https://github.com/siyuan-liu31/animeflow/archive/refs/heads/main.zip) をダウンロードして展開します。
2. スクリプトや参考資料を含む `skills/jianying-anime-edit` フォルダーを丸ごと、対象プロジェクトの `.agents/skills/` にコピーします。
3. `.agents/skills/jianying-anime-edit/SKILL.md` があることを確認し、そのプロジェクトで Codex の新しいセッションを開きます。

## 使用例

ファイル名やフォルダー名は手元のものに置き換えてください。まずは短い区間で試せます。

> $jianying-anime-edit で参考動画を分析して、「素材」フォルダーから別々のキャラクターを選び、冒頭8秒を仮編集してください。短いカットと長いカットのリズムを保ち、人物が切り替わるときは目線と走る方向を合わせてください。フィルターと色調補正を反映した字幕なしのラフカットとカット位置の一覧を見せて、私の承認を待ってください。

既存の編集を部分的に直す場合は、各バージョンのどこを残したいか伝えます。

> $jianying-anime-edit で第2版と第3版を比べてください。第2版のカメラワークを残し、振り向く動きはより滑らかな第3版を使ってください。変更は12〜16秒の区間だけに限定し、旧版を保存してください。それ以降のカットがビートからずれていないかも確認してください。

## ツールと動作条件

| 作業 | ツールと対象範囲 |
| --- | --- |
| カット分析、速度変化、トランジションの設計 | [スキルの手順](skills/jianying-anime-edit/SKILL.md)に沿って Codex が映像とカット位置を確認します。分析や書き出しの範囲はローカル環境のツールによって異なります。 |
| 素材の検索 | [inventory.py](skills/jianying-anime-edit/scripts/inventory.py) はフォルダーや CSV、TSV、JSON、JSONL の一覧を読み込みます。独自の列名にも対応しています。検索対象はパスと既存のタグです。人物や動作は映像で確認します。 |
| タイムラインの検証 | [timeline.py](skills/jianying-anime-edit/scripts/timeline.py) は確定したフレーム番号からカット表を作成し、対応する剪映の下書き ZIP と固定フレームレートの動画を検証できます。 |
| 剪映の下書き作成 | 剪映のプロジェクトには標準で VCut を使います。編集ソフト、レンダリングエンジン、素材ライブラリは同梱していません。 |

両スクリプトは Python 3.10 以降の標準ライブラリを使います。メディア情報の取得と書き出した動画のタイムスタンプ検証には `ffprobe` も必要です。以下のテストには動画素材は不要です。

## テストとフィードバック

リポジトリのルートで実行します。独自の列名、同名ファイル、ファイルの欠落、分数フレームレート、カット位置のずれ、下書きの参照先の欠落を確認します。

```sh
python3 -m unittest discover -s tests -v
```

[Issue を作成](https://github.com/siyuan-liu31/animeflow/issues)する際は、フレームレート、対象区間、期待した結果と実際の挙動をお知らせください。架空のファイル名を使った最小限の例を添え、非公開の素材、ディレクトリ一覧、アカウント情報、下書き一式の投稿はお控えください。

## ライセンス

コードとスキルには [MIT ライセンス](LICENSE)が適用されます。無音プレビューは非商用の展示のみ許諾されており、MIT ライセンスの対象外です。編集には利用許諾のある素材をご用意ください。
