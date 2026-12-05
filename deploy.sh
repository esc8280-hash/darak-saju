#!/bin/sh
# 다락 사주 → GitHub Pages 배포 스크립트
# 사용법: sh github/deploy.sh [저장소이름]   (기본값: darak-saju)
# 전제: esc8280-hash 계정에 해당 이름의 (공개) 저장소가 이미 만들어져 있어야 함.
#       픽클은 저장소를 새로 만들 권한이 없어 사용자가 github.com/new 에서 직접 만들어야 한다.
set -e

OWNER=$(gh api user --jq .login)
REPO=${1:-darak-saju}
SRC=/workspace/downloads/다락사주.html
WORK=/workspace/github/work-$REPO

echo "== 1. 로컬 준비: $OWNER/$REPO =="
rm -rf "$WORK"
mkdir -p "$WORK"
cp "$SRC" "$WORK/index.html"
cd "$WORK" || exit 1
git init -q -b main
git config user.name "$OWNER"
git config user.email "$(gh api user --jq .id)+$OWNER@users.noreply.github.com"
git add -A
git commit -q -m "다락 사주: 정통 만세력 & 10년 운세 자가 감정 웹앱" || true

echo "== 2. 푸시 =="
git remote add origin "https://github.com/$OWNER/$REPO.git" 2>/dev/null || true
git push -u origin main

echo "== 3. GitHub Pages 활성화 =="
gh api -X POST "repos/$OWNER/$REPO/pages" -f 'source[branch]=main' -f 'source[path]=/' 2>&1 || \
  gh api -X PUT "repos/$OWNER/$REPO/pages" -f 'source[branch]=main' -f 'source[path]=/'

echo "== 4. 빌드 대기 =="
i=0
while [ $i -lt 20 ]; do
  status=$(gh api "repos/$OWNER/$REPO/pages" --jq .status 2>/dev/null || echo "unknown")
  echo "  status=$status"
  [ "$status" = "built" ] && break
  i=$((i + 1))
  sleep 15
done

echo "== 5. 실제 주소 확인 =="
URL="https://$OWNER.github.io/$REPO/"
for n in 1 2 3 4 5 6; do
  code=$(curl -s -o /tmp/page.html -w '%{http_code}' "$URL")
  echo "  $URL -> HTTP $code"
  [ "$code" = "200" ] && break
  sleep 15
done
echo "  title: $(grep -o '<title>[^<]*</title>' /tmp/page.html | head -1)"
echo "  bytes: $(wc -c < /tmp/page.html)"
echo "FINAL URL: $URL"
