# EvvBlink-LyraPlus のビルドと検証

[EvvKoyori-M5StickS3](../EvvKoyori-M5StickS3/BUILD.md) と同じ構成・ライフサイクルフック（`product.json`・`build.py`・`simulate.py`・`simulation/server.py`）へ統一しました。

## 構成

| 場所 | 用途 |
| --- | --- |
| [product.json](product.json) | `id: blink-lyra-plus`、`build_profiles: {target: linux-armv7, simulation: linux-host}`、`build_runtime: wslc` |
| [build.py](build.py) | `validate` / `prepare` / `build`（ARMv7 クロスビルド）/ `simulation`（ホスト Linux ビルド） |
| [simulate.py](simulate.py) | `start` / `run` / `status` / `test` / `stop` / `logs`（既定ポート `8812`） |
| [simulation/server.py](simulation/server.py) | `local_devices`（`gpio-sim`）+ Web Bridge + `.evv/simulation/blink` の起動ラッパー |
| `repos/tools/` | EVV/2 共通ツール（`simulation/`・`renode/`・`wslc/`）をローカル同期 |

## コマンド

```sh
evv product validate
evv product build    # ARMv7 (arm-linux-gnueabihf-g++)
evv sim build        # ホスト Linux ビルド
evv sim start        # Linux / WSL root
evv sim status
evv sim test
evv sim logs
evv sim stop
```

Windows ARM64 PowerShell では OpenVMM バックエンドも利用できます（現行の OK 条件は WSL `local` と OpenVMM の両方で合格）。

```powershell
evv sim build --simulator openvmm
evv sim start --simulator openvmm
evv sim status --simulator openvmm
evv sim test --simulator openvmm
evv sim logs --simulator openvmm
evv sim stop --simulator openvmm
```

## 検証範囲

- 実機向け ARMv7 バイナリ（`.evv/blink`）とホスト Linux シミュレーション（`.evv/simulation/blink`）は別ビルドです。
- 仮想 GPIO の作成には `gpio-sim` と configfs が有効な Linux / WSL root 環境が必要です。
