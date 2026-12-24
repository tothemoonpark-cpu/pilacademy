#!/bin/bash
# 연구소 「반려동물 노트」 — 미리 만들어 둔 날짜 꾸러미(data/YYMMDD.json) 가운데 오늘(한국)까지의 것을 더한다. 이미 있는 글은 건너뛴다.
export TZ=Asia/Seoul LC_ALL=C.UTF-8; T=$(date +%y%m%d); D=.github/daily/note
for f in $(ls $D/data/*.json | sort); do n=$(basename $f .json); [[ "$n" > "$T" ]] && continue
  python3 $D/apply.py . $f || { git checkout -q -- .; git clean -fdq notes; echo "::error::노트 $n 실패"; exit 1; }
  git checkout -q -- columns.html; git rm -q --cached --ignore-unmatch $f; mkdir -p $D/done; mv $f $D/done/; rm -f $D/done/*.json
done
L=$(ls $D/data/*.json 2>/dev/null | tail -1); L=$(basename "$L" .json); [[ "$L" < "$(date -d '+3 day' +%y%m%d)" ]] && echo "::error::노트 꾸러미가 $L 까지뿐입니다" && exit 3; exit 0
