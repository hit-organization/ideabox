#!/bin/sh
# すべての自動テストを順に動かす。各テストの最後に出るエラー一覧（errors / ERRORS）が空なら合格。
# 使い方: sh tests/run_all.sh   （初回は: pip install playwright && python -m playwright install chromium）
cd "$(dirname "$0")"
for t in test_nav test_transfer test_link test_fuse test_admin test_reset test_xss test_arcade test_bouken test_chio_medal test_chio_nx test_chio_oto test_deco_skin test_boxhome test_season test_shop test_refund test_pvsync test_machisync test_tsunagu test_vault test_word test_sky test_elec test_elec_pc test_seed test_odai test_sound test_safe test_phrase; do
  echo "===== $t"
  python3 $t.py 2>&1 | grep -v "^\[agent-proxy\]" | tail -6
done
