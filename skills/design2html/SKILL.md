---
name: design2html
description: "Design spec MD 파일을 읽어 해당 디자인 시스템의 토큰·컴포넌트·레이아웃을 충실히 반영한 single-file HTML 쇼케이스 페이지를 생성한다. Triggers: /design2html, 디자인 HTML 만들어, design to html, 디자인 스펙 페이지, showcase page, design spec to webpage"
user-invocable: true
argument-hint: "<name or path> [--content <topic>] [--lang ko|en]"
---

# Design2HTML — Design Spec to Showcase HTML

Design spec MD 파일 하나를 입력받아, 해당 디자인 시스템을 **충실히** 반영한 single-file HTML 페이지를 생성하는 스킬.

## CRITICAL RULE: Borderless by Default (테두리 금지) — 절대 규칙

> 🚫 **이 스킬로 만드는 모든 HTML은 장식용 테두리를 쓰지 않는다. 예외 없음.**
> spec 파일에 border가 뭐라고 적혀 있든 **출력에는 반영하지 않는다.** 위반 시 출력 금지.

**생성 결과물에서 장식용 테두리(border)를 기본적으로 쓰지 말 것. 특히 `border-left` 세로 강조선(accent line)은 절대 금지.**

- `border-left: Npx solid <color>` 형태의 왼쪽 강조 라인은 **전면 금지** (최우선 하드 룰)
- 그 외 장식용 `border` / `border-top|right|bottom` 도 **기본 사용 안 함** — 카드·callout·패널·인용·강조 요소는 `background`(톤 차이), `box-shadow`, 또는 여백(spacing)으로 구분
- 섹션 구분이 꼭 필요할 때만 얇은 hairline divider 1개 허용 (단, 색 강조 막대·accent bar 형태 금지)
- 이 규칙은 모든 spec에 공통 적용되며, **spec 자체에 border 규칙이 명시되어 있어도 생성 시 무시/생략**한다 (spec 파일 원문은 디자인 시스템 충실 재현용이므로 그대로 두되, 출력 HTML에는 반영하지 않음)
- `border-radius` / `box-sizing:border-box` 는 테두리가 아니므로 무관 (그대로 사용)
- 생성 후 self-check (필수, **하드 게이트**): `border` grep → `border-radius`·`border-box` 제외하고 `border`/`border-left` 등 장식 테두리가 하나라도 있으면 전부 제거(background/box-shadow/여백으로 대체)하고 재검증. 통과 못 하면 출력 금지

## CRITICAL RULE: 단어단위 줄나눔 (word-break) — 절대 규칙

> 🚫 **줄을 바꿀 때 단어 중간에서 자르지 말 것. 한글·영문 용어 모두 단어(어절) 단위로만 줄나눔한다.**

- `body`(또는 텍스트 루트)에 **`word-break: keep-all;`** 를 반드시 넣는다 — 한글이 글자 단위로 끊기는 것을 막고 공백/어절 단위로만 줄바꿈
- 함께 `line-break: strict;` 권장. 아주 긴 토큰(URL·코드)만 `overflow-wrap: break-word;` 로 예외 처리
- `word-break: break-all` / `break-word`(전역) 는 **금지** — 단어를 글자 단위로 쪼갬
- 생성 후 self-check (필수, **하드 게이트**): CSS에 `word-break:keep-all` 이 없거나 `word-break:break-all` 이 있으면 교정 후 재검증. 통과 못 하면 출력 금지

## CRITICAL RULE: 텍스트 폭을 인위적으로 좁히지 말 것 (No Artificial Text Width Cap) — 절대 규칙

> 🚫 **제목이나 본문을 `max-width: NNch` 로 좁혀서 단어 한두 개가 다음 줄로 떨어지게 만들지 말 것.**
> 사용자가 가장 자주 지적하는 결함이다: "이런거 좀 안짤리게 width 충분히 키우자".

측정 기준(measure)을 지키려고 `max-width: 20ch` 같은 값을 h1에 걸면, 컨테이너에 남는 공백이 충분한데도
제목이 강제로 줄바꿈되고 마지막 한 단어만 외톨이로 떨어진다(orphan). 여백은 미덕이지만 **잘린 제목은 결함**이다.

- **h1 / hero 제목**: `max-width` 를 `ch` 단위로 걸지 말 것. `max-width:100%` 로 두고 **`text-wrap: balance;`** 를 넣어
  브라우저가 줄을 균등하게 나누게 한다. 한 줄에 들어가면 한 줄로 흐르게 둔다.
  ```css
  h1{ max-width:100%; text-wrap:balance; }   /* ✅ */
  h1{ max-width:20ch; }                      /* 🚫 마지막 단어가 혼자 떨어짐 */
  ```
- **h2 / h3 / 카드 타이틀**: 동일. `ch` 캡 금지, 필요하면 `text-wrap:balance` 만 추가
- 🚫 **본문·리드·설명문·figcaption 에도 `ch` 캡을 걸지 말 것 (2026-08 강화).** 이전 판은 "최소 85ch"를 허용했는데
  그것도 결함으로 지적됐다. **본문 텍스트의 폭은 컨테이너(`.wrap` 의 `max-width`)가 정한다.** 텍스트 요소에
  별도 `max-width` 를 주지 않는 것이 기본값이다.
  ```css
  .wrap{ max-width:1200px; margin:0 auto; padding:0 24px; }  /* 폭은 여기서만 정한다 */
  p{ margin-bottom:16px; }                                    /* ✅ 캡 없음 */
  p{ max-width:92ch; }                                        /* 🚫 컨테이너보다 좁아 오른쪽이 비어 보인다 */
  .lead{ max-width:88ch; }                                    /* 🚫 같은 이유로 금지 */
  ```
  사용자가 반복해서 지적하는 증상이 **"텍스트가 들어가는 부분만 width 가 작다"** 이기 때문이다.
  카드·표·그림은 컨테이너를 꽉 쓰는데 문단만 좁으면 오른쪽 정렬선이 깨져 보인다.
- 🚫 **px 캡도 동일하게 금지다 (2026-08 강화 2차).** `ch` 를 피해 `max-width:880px` 처럼 px 로 걸어도
  같은 결함이다 — 컨테이너(1240px)보다 좁은 값을 텍스트 요소에 직접 거는 순간 문단만 일찍 줄바꿈되고
  블록마다 폭이 제각각이 된다. 실제 위반 사례: `.sec-sub{max-width:880px}` 를 두고 gantt·카드는 1240px
  를 쓰다가 "줄나눔 이상하다 / width 통일해라" 지적을 받고 캡을 전부 제거했다 (travel.html, 2026-08-31).
- **문서 전체에서 폭을 정하는 곳은 딱 한 곳, 컨테이너다.** `.wrap{max-width:1240px;margin:0 auto;padding:0 48px}`
  하나로 통일하고, 그 안의 텍스트·불릿·문단·리드에는 `max-width` 를 일절 주지 않는다. 텍스트 요소에
  `max-width` 가 허용되는 경우는 위 "예외 두 가지"(footer 부가 블록, 그리드 셀 내부)뿐이다.
- **읽기 편의가 필요하면 컨테이너 자체를 좁혀라.** 문단에 캡을 거는 대신 그 섹션의 `.wrap` 을 좁은 변형
  (예: `.wrap.narrow{max-width:900px}`)으로 바꾼다. 그러면 제목·문단·그림이 **같은 폭**으로 정렬된다.
- **예외 두 가지만 허용**: (1) footer 의 부가 설명 블록처럼 의도적으로 작은 텍스트 덩어리,
  (2) 2단 이상 그리드의 셀 내부(셀 폭이 이미 컨테이너보다 좁아 추가 캡이 불필요).
- **이미지에는 반대로 캡이 필요하다.** 논문 그림 등을 embed 할 때 원본이 크면 `max-width` 로 줄이고
  `margin:0 auto` 로 가운데 정렬한다. 세로로 긴 그림은 더 좁게(예: 520px) 별도 클래스를 준다.
  텍스트는 컨테이너를 꽉 채우고, 그림은 적정 크기로 줄이는 것이 기본 조합이다.
- **`<br>` 수동 줄바꿈 금지**: 폭이 부족해 보여도 `<br>` 로 끊지 말 것. 뷰포트가 바뀌면 엉뚱한 위치에서 깨진다
- **`white-space: nowrap` 으로 해결하려 하지 말 것**: 가로 오버플로의 주범이며 가로 스크롤 금지 규칙과 충돌
- 이 규칙은 가로 스크롤 금지 규칙과 충돌하지 않는다. 목표는 **컨테이너 폭까지는 쓰되 넘지 않는 것**이다

**생성 후 self-check (필수, 하드 게이트)**: (1) `grep -n "max-width" file.html` → 허용되는 매치는
**컨테이너(`.wrap` 류) 1곳 + `@media(max-width:...)` 쿼리 + 이미지 캡** 뿐이다. 텍스트 요소
(p, li, ul, .sec-sub, .lead, h1~h3, figcaption 등)에 걸린 `max-width` 는 단위가 `ch` 든 `px` 든 `%` 든
전부 제거한다. 제목류는 제거 후 `text-wrap:balance` 로 대체, 본문류는 그냥 제거한다.
(2) Playwright 스크린샷에서 **문단 오른쪽 끝이 카드·표·그림의 오른쪽 끝과 맞는지** 확인 → 문단만 짧게 끝나면 캡이 남아 있는 것이다.
(3) **제목 마지막 줄에 단어가 1개만 남아 있는지** 눈으로 확인 → 있으면 폭 캡을 풀고 재캡처.
통과 못 하면 출력 금지.

## CRITICAL RULE: Minimum Readable Font Size

**메타·라벨·캡션·footer 등 어떤 보조 텍스트도 너무 작게 깔지 말 것. 가장 작은 글씨에 하한을 둔다.**

- **최소 폰트 크기 13.5px** — meta, label, caption, facet, badge, footer, fine-print 전부 포함. 그 이하로 줄이지 말 것
- `"{111} facets · 105–1365 atoms"` 같은 메타/라벨 줄을 11~12px로 깔지 말 것 → **13.5px 이상**
- 본문 15px+, 보조/캡션/footer 13.5~14px, 강조/제목은 그 이상. 11px 이하 폰트는 **전면 금지**
- mono 폰트 라벨은 시각적으로 더 작아 보이므로 특히 13.5px 미만으로 두지 말 것
- 생성 후 self-check (필수, **하드 게이트**): `font-size:` 값을 전부 grep 하여 **13.5px(또는 0.84rem) 미만**이 하나라도 있으면 — `12px`·`12.5px`·`11px`·`0.75rem`·`0.8rem` 같은 흔한 위반 포함 — 전부 13.5px 이상으로 올리고 재검증. 통과 못 하면 출력 금지

## CRITICAL RULE: No Light Gray Text (회색 글씨 가독성)

**실제 정보를 담은 텍스트에 연한 회색을 쓰지 말 것. 회색 보조 텍스트는 한 톤 더 진하게 한다.**

- 보조·캡션·라벨·메타·footer 등 muted 텍스트도 흰 배경 기준 **대비비 ≥ 4.5:1 (WCAG AA)** 를 만족해야 한다
- 구체 하한: 콘텐츠 텍스트 색은 **`#5a6573`보다 연하게 두지 말 것**. `#9aa3af`·`#b5bdc9`·`#c0c8d0`·`#ccc`·`#bbb` 같은 연회색을 **본문/라벨/캡션/메타/표 셀에 쓰지 말 것**
- 연회색(대략 `#9`·`#a`·`#b`·`#c`로 시작하는 밝은 회색계열)은 **placeholder·disabled·pending 상태 전용** — 읽어야 할 정보엔 금지
- spec의 muted/secondary 토큰이 너무 연하면(흰 배경 대비 4.5:1 미만) 한 단계 진한 톤으로 끌어올려 쓸 것
- 생성 후 self-check (필수, **하드 게이트**): `color:`에 연회색이 **실제 콘텐츠 텍스트**에 쓰였으면 진한 회색(`#5a6573` 이하 어두운 톤)으로 교정. placeholder/disabled/pending만 예외

## CRITICAL RULE: No Invented Styles

**`specs/` 폴더에 있는 built-in 스펙 또는 사용자가 직접 제공한 MD 파일만 사용할 것.**

- "dark mode", "brutalist", "glassmorphism", "terminal", "swiss" 등 임의 스타일을 발명하여 생성하는 것은 **금지**
- 사용자가 스타일을 지정하지 않으면 반드시 리스트를 보여주고 선택을 받을 것
- specs/ 폴더에 없는 스타일명을 사용자가 말하면 "해당 스펙이 없습니다. 아래 중 선택하세요"로 안내
- 여러 스타일을 동시에 생성할 때도 각각 built-in spec 기반이어야 함

## CRITICAL RULE: Korean Word-Break (어절 줄바꿈)

**한글 텍스트는 글자(음절) 단위가 아니라 어절(단어) 단위로 줄바꿈되어야 한다.**

- 브라우저 기본값은 CJK를 임의의 글자 사이에서 끊는다 → "밀도범함수이 / 론" 처럼 단어 중간이 잘리는 흉한 줄바꿈이 발생
- `body`에 반드시 다음을 적용 (모든 자식 요소가 상속):
  ```css
  word-break: keep-all;      /* 한글은 공백(어절) 경계에서만 줄바꿈 */
  overflow-wrap: break-word; /* 공백 없는 초장문 토큰/URL 대비 안전장치 */
  ```
- 표 셀(`td`/`th`), 카드, callout, pill 등 한글이 들어가는 **모든** 컨테이너가 이 규칙을 상속해야 한다
- `white-space: nowrap`을 한글 긴 문구에 쓰지 말 것 — 가로 오버플로·갑작스러운 잘림(cut-off)의 주범이다. 폭이 좁으면 nowrap 대신 `word-break: keep-all`로 어절 줄바꿈에 맡긴다
- 제목(`h1` 등)에 `<br>`로 수동 줄바꿈을 박지 말 것 — 폭이 충분하면 자연스럽게 한 줄로 흐르게 두고, 좁으면 keep-all이 어절 단위로 처리한다
- **생성 후 self-check (필수)**: `word-break` 를 grep 하여 `keep-all` 이 `body`에 존재하는지 확인. 없으면 즉시 추가하고 재검증

## CRITICAL RULE: Center Table Cells (표 센터링)

**모든 표(`table`)의 셀(`th`/`td`)은 기본적으로 가운데 정렬(center)한다.**

- 기본값: `table th, table td { text-align: center; vertical-align: middle; }`
- 예외 1열: 행의 첫 열이 항목명/라벨(모델명, 카테고리 등)이면 그 열만 `text-align:left` 허용.
- 숫자 열은 가운데 또는 우측(`tabular-nums`) 정렬 — 좌측으로 흩뜨리지 말 것.
- 헤더(`th`)도 셀과 같은 정렬을 따르게 해 열이 위아래로 시각적으로 정렬되게 한다.
- **생성 후 self-check**: 표 셀이 브라우저 기본 left 로 방치돼 들쭉날쭉하지 않은지 확인하고 center 로 교정.

## CRITICAL RULE: Table Line Breaks (표 셀 줄나눔 제어)

**표를 만들 때 셀 안 텍스트가 어디서 줄바꿈될지 반드시 의식하고 제어한다.** 브라우저 기본 줄바꿈에 방치하면 "S(298 K) 계산 / calc. (J mol-1 K-1)"처럼 단위, 숫자, 괄호 중간에서 끊겨 읽기 어려워진다.

- **단위, 수치는 절대 중간에서 끊기지 않게**: `298&nbsp;K`, `J&nbsp;mol<sup>-1</sup>&nbsp;K<sup>-1</sup>`, `1.5&nbsp;eV`처럼 숫자-단위 사이는 `&nbsp;`로 묶는다.
- **헤더가 길면 `<br>`로 의도된 위치에서 나눈다**: 라벨 줄 + 단위 줄 2단 구성이 기본. 예: `<th>S(298&nbsp;K) calc.<br><span style="font-weight:400">(J&nbsp;mol<sup>-1</sup>&nbsp;K<sup>-1</sup>)</span></th>` — 단위 줄은 font-weight를 낮춰 시각적으로 종속시킨다.
- **짧은 헤더, 라벨 셀에는 `white-space:nowrap` 허용** (한글 긴 문구 금지 규칙과 별개 — 단위, 짧은 라벨은 nowrap이 정답). 긴 서술형 셀은 keep-all에 맡긴다.
- **병기(ko / en) 헤더는 슬래시에서만 끊기게**: 두 언어 각각은 nbsp로 묶고, `/` 앞뒤 공백만 일반 공백으로 남긴다.
- **생성 후 self-check (필수)**: 실제 렌더 폭(또는 스크린샷)에서 각 헤더가 의도한 위치에서만 줄바꿈됐는지 확인. 괄호 여는 위치, 지수 위첨자, 숫자-단위 사이에서 끊겼으면 nbsp/`<br>`로 교정.

## CRITICAL RULE: Plain Technical Korean (비유 금지, 기술 보고서 톤)

**과학, 공학 리포트의 한국어는 유희적이거나 비유적인 표현 없이 명확하게 쓴다.**

- 금지 예: "무너졌다", "엉뚱한 답", "폭발", "치솟는다", "껌값", "천장에 걸리다", "자멸", "돌아갔다고 맞은 것은 아니다" 같은 메타포와 구어체 표현.
- **모델 비교의 비유 표현 금지**: "강한 모델", "약한 모델", "소형 모델", "상위 모델" 대신 구체적으로 쓴다 — 모델명 직접 명시 ("Claude Sonnet 5"), "파라미터 수가 적은 모델", "벤치마크 점수가 높은 모델" 등. "격차", "지능"도 비교 문맥에서는 측정 지표명으로 대체.
- 대체: 실패 원인과 단계를 사실 그대로 서술한다. 예: "실행 단계에서 오류로 중단됐다", "요구된 물성과 다른 값을 계산했다", "비용이 약 200배 높다".
- 제목도 동일: "실패 분석: 어디서 어떻게 무너졌나" (금지), "실패 원인 분석" (권장).
- 약어는 쓰지 말 것. 일반 독자가 알아들을 수 있는 풀어쓴 명칭을 사용한다 (표준 기술 용어 MD, DFT, MACE 등은 허용). 자체 발명 약어(WF, PRIN 등)는 반드시 풀어쓴다: Workflow, Principle.
- 본문에 가운뎃점(U+00B7)을 쓰지 말 것. 나열은 쉼표나 조사로 잇는다.
- **문체는 문서 전체에서 하나로 통일한다.** 보고서 기본은 입니다체. 한다체와 입니다체를 섞지 말 것. 생성 후 self-check: 종결어미를 훑어 혼용 발견 시 교정.
- 모델명 등 고유명사는 공식 표기를 쓰고, 규모 같은 핵심 사양은 괄호로 병기한다. 예: "DeepSeek-V4-Flash (284B parameters)".
- **제목·헤딩도 동일 적용 (서사형 제목 금지)**: 본문 메타포만이 아니라 **제목의 수사적 패턴** 전체가 금지 대상이다. 모든 h1~h3, 섹션 타이틀, 카드 타이틀은 **명사구 형태의 기술 보고서 제목**이어야 한다.
  - 금지 패턴: 질문형 제목 ("왜 이 과제인가"), 접속사로 시작하는 극적 전환 ("그러나 공백이 있다", "하지만", "그래서"), 대구·리듬형 제목 ("세 철학, 세 숫자"), 서술문 제목 ("X는 실패한다", "Y가 답이다"), 인용부호로 감싼 선언 ("...는 없다"), 은유적 명사 ("지형", "공백", "병목", "격차의 원인은 ...이 아니라 ...").
  - 권장 대체: "연구 배경", "관련 연구 동향", "기존 시스템의 한계", "성능 평가 결과", "개발 철학별 검증 결과" 같은 명사구.
  - 핵심 메시지(key message) 한 줄도 동일: "A가 아니라 B" 대조 수사 대신 "차이는 B에서 발생" 식의 사실 서술로 쓴다.
- 🚫 **제목 끝에 수량 표현을 덧붙이지 말 것 (2026-08 추가).** "단서 하나", "공통 전제 하나", "유의할 점 한 가지", "질문 두 개" 처럼
  명사 뒤에 `하나 / 한 가지 / 두 개` 를 붙이는 습관은 한국어 제목에서 어색하다. **그냥 명사로 끝낸다.**
  - 🚫 `단서 하나` / `공통 전제 하나` / `남은 질문 하나`  → ✅ `단서` / `공통 전제` / `남은 질문`
  - 본문에서 개수를 세는 것은 정상이다("근거는 세 가지입니다"). 금지 대상은 **제목**이다.
- 🚫 **한자어 압축 표현 대신 통용 영어나 쉬운 말을 쓸 것.** 독자가 전공자라도 학술 논문에서 쓰지 않는 조어는 피한다.
  - 🚫 `재현성의 상한` → ✅ `reproducibility ceiling`
  - 🚫 `기술자(descriptor 의미로)` → ✅ `descriptor`
  - 🚫 `총설` → ✅ `review`   /   🚫 `말뭉치` → ✅ `corpus`   /   🚫 `이송과 분주` → ✅ `하드웨어`
  - 판단 기준: **그 분야 사람이 실제로 말할 때 쓰는 단어인가.** 억지 번역은 의미를 흐린다. 원어가 표준이면 원어를 쓴다.
- 🚫 **주어가 모호한 제목 금지.** `분야가 인정한 …` 처럼 "분야", "업계", "학계"가 주어면 누구인지 특정한다.
  - 🚫 `분야가 인정한 핵심 병목` → ✅ `SDL 연구자들이 인정하는 핵심 병목`
- 생성 후 self-check: 위 금지 표현을 grep 하고, **추가로 모든 제목(h1~h3)과 key message를 하나씩 읽어** 질문형·접속사 시작·대구·서술문·은유 명사·수량 접미사가 있으면 명사구 기술 제목으로 교체. 단어 grep만으로는 문체 위반이 걸리지 않으므로 제목 전수 검토는 생략 불가.

## CRITICAL RULE: Font Size Scale (글꼴 크기 체계)

**글꼴 크기는 소수의 단계로 통일하고, 본문 최소 크기를 지킨다.**

- 허용 단계 예시 (5단계 이내): 본문 15.5px / 보조(캡션, 서브텍스트) 15px / 칩과 뱃지 13px / 소제목 17~20px / 섹션 제목 21px 이상.
- 본문과 표 셀은 15px 미만 금지. 13px 이하는 뱃지, 칩 같은 보조 라벨에만 허용.
- 같은 역할의 텍스트(예: 모든 카드 본문, 모든 캡션)는 반드시 같은 크기.
- 생성 후 self-check: `font-size` 값을 grep 하여 5단계를 넘거나 본문이 15px 미만이면 스케일로 교정.

## CRITICAL RULE: Standalone File (단일 파일 원칙)

**리포트 HTML은 파일 하나로 완결한다.**

- 이미지는 base64 data URI로 내장. 큰 렌더 이미지는 폭 900px 정도로 리사이즈 후 내장해 파일 크기를 관리한다.
- 외부 CSS나 JS 의존 금지. 웹폰트 링크는 허용하되, 오프라인에서 시스템 폰트로 자연스럽게 대체되는지 확인.

## STYLE RULE: 장식 액센트 절제

- 카드나 노트 박스의 `border-left` 색 액센트 선은 기본적으로 쓰지 않는다. 구분은 배경색과 테두리(border 1px)로 충분하다.

## CRITICAL RULE: Chemical Formula Subscripts (화학식 아래첨자)

**화학식·조성식의 화학량론 숫자는 반드시 `<sub>`로 렌더한다. 평문 "LiNiO2"로 두지 말 것.**

- 화학량론 아래첨자(stoichiometric subscript)는 `<sub>`: `LiNiO<sub>2</sub>`, `Al<sub>2</sub>O<sub>3</sub>`, `LiCoO<sub>2</sub>`, `LiMn<sub>2</sub>O<sub>4</sub>`, `LiFePO<sub>4</sub>`, `Na(NiMnFe)O<sub>2</sub>`, `O<sub>2</sub>`, `H<sub>2</sub>O`, `CO<sub>2</sub>`, `V<sub>O</sub>`(산소 공공) 등.
- **조성 코드/비율**(NCM811, NCM622, 811 vs 523 등 Ni:Co:Mn 비율 라벨)은 화학식이 아니라 라벨이므로 아래첨자 안 함 — 그대로 둔다.
- `sub{font-size:0.72em; line-height:0}` 정도로 두어 baseline이 흐트러지지 않게 한다. 아래첨자는 보조 기호이므로 **최소폰트(13.5/15px) 규칙의 예외** — 본문이 규칙을 만족하면 sub가 ~11px여도 허용.
- 생성 후 self-check (하드 게이트): 본문·표·캡션·라벨의 화학식에서 원소기호 바로 뒤 숫자가 평문(예: `O2`, `Al2O3`, `LiNiO2`)으로 남아있으면 전부 `<sub>`로 교정하고 재검증.

## CRITICAL RULE: No Horizontal Scroll (가로 스크롤 금지) — 절대 규칙

> 🚫 **사용자는 스크롤을 싫어한다. 어떤 뷰포트 폭에서도 가로 스크롤이 생기면 안 된다.**

- 넓은 flow diagram·파이프라인·타임라인·스트립을 `min-width` + `overflow-x:auto`로 만들지 말 것 — **전면 금지 패턴**
- 대신 둘 중 하나로 뷰포트 안에 맞춘다: (1) 요소를 컴팩트하게 축소해 한 줄에 fit, (2) `flex-wrap:wrap`으로 줄바꿈. 목표: 1440px에서 한 줄, 그 이하에선 wrap — 스크롤은 절대 아님
- 표(table)도 컬럼 축소·폰트 조정으로 우선 해결. `overflow-x:auto` 컨테이너는 최후의 수단이 아니라 **금지**
- `white-space:nowrap` 남용이 가로 오버플로 주범 — 긴 문구엔 쓰지 말 것
- 생성 후 self-check (필수, **하드 게이트**): Playwright로 1440/1280/1024px 뷰포트에서
  `document.documentElement.scrollWidth - window.innerWidth === 0` 확인. CSS에서
  `overflow-x:auto|scroll` grep → 발견 시 wrap/축소로 대체. 통과 못 하면 출력 금지

## CRITICAL RULE: 방향성 border 강조 금지 (No Directional Border Accents) — 절대 규칙

> 🚫 **`border-left` / `border-top` / `border-right` / `border-bottom`로 요소를 강조하지 말 것.** 사용자가 가장 싫어하는 패턴.

- 상태·카테고리·강조 표시는 **배경 틴트(연한 background)** 또는 **텍스트 색**으로만. 왼쪽 컬러 바(accent border) 절대 금지.
- 카드/칩/이벤트/알림 박스 등 어디에도 방향성 border accent 쓰지 말 것.
- 예외: table 셀 구분선, 실제 4면 균일 테두리(`border: 1px solid`)는 허용. 한 면만 두껍게/색을 넣는 것이 금지 대상.
- PreToolUse 훅(`skill-reminder.py`)이 `border-(left|top|right|bottom)` 추가를 감지해 경고함 — 뜨면 배경 틴트로 교체.

## CRITICAL RULE: 내부 스크롤 영역 금지 (No Inner Scroll Containers) — 기본 규칙

> 🚫 **요소 내부에 스크롤 영역을 만들지 말 것.** 콘텐츠는 세로로 전부 펼쳐서 표시하고, 스크롤은 **페이지 전체 스크롤 하나**로만 한다.

- `overflow-y:auto|scroll` + `max-height`/고정 `height`로 잘라내는 패널·리스트·컬럼 — **금지 패턴**. 콘텐츠가 길면 컨테이너가 자연스럽게 길어지고 페이지가 스크롤되게 둔다.
- 카드 리스트, 칸반 컬럼, 사이드 패널, 타임라인 등 전부 natural height. `height:100vh` 안에 구겨넣지 말 것.
- 커스텀 스크롤바(3px thumb 등)를 만들 일 자체가 없어야 정상. 전역으로 바도 숨김:
  ```css
  * { scrollbar-width: none; }          /* Firefox */
  *::-webkit-scrollbar { display: none; } /* Chrome/Safari */
  ```
- sticky header는 페이지 스크롤 기준으로 동작시키면 됨 (`position:sticky; top:0`).
- 예외: 사용자가 특정 영역의 내부 스크롤을 명시적으로 요청한 경우만.

## CRITICAL RULE: Fully Standalone Single File (완전 단일 파일) — 절대 규칙

> 🚫 **산출 HTML은 네트워크 0으로 열려야 한다. 그림·폰트가 외부 파일/CDN에 있으면 standalone이 아니다.**

- **이미지**: 전부 base64 data URI로 embed. 별도 assets 폴더·상대경로 `<img src="foo.png">` 금지.
  큰 렌더는 800~900px로 다운스케일 + PNG quantize(255색) 후 embed, 아이콘·레전드는 96~256px로 축소 embed
- **폰트**: Google Fonts `<link>` 금지. woff2(latin subset, variable font면 1파일로 400–900 커버)를
  base64 `@font-face`로 embed: `src:url(data:font/woff2;base64,...) format('woff2')`
  (Inter latin variable ≈ 48KB → b64 63KB로 충분히 작음)
- **데이터**: 위젯이 쓰는 JSON도 `<script>` inline
- 생성 후 self-check (필수, **하드 게이트**): (1) `grep`으로 `src=`·`<link`에 `http`/상대경로
  리소스가 없는지 확인 (`<a href>` 하이퍼링크는 허용), (2) Playwright에서 **모든 http(s) 요청을
  abort**한 상태로 열어 폰트 로드(`document.fonts.check`)·이미지(`naturalWidth>0`)·JS 에러 0 확인.
  통과 못 하면 출력 금지

## CRITICAL RULE: Select 화살표 위치 (dropdown chevron inset) (2026-11-30 사용자 지적)

> 🚫 **`<select>`의 브라우저 기본 화살표를 그대로 두지 말 것.** pill이나 둥근 모서리 select에서는 기본 화살표가 오른쪽 끝에 붙어 모서리 곡선과 겹쳐 보인다.

- `appearance:none; -webkit-appearance:none;`으로 기본 화살표를 끄고, inline SVG chevron을 `background-image`로 넣는다.
- 화살표는 오른쪽 끝에서 **14px 안쪽**에 둔다: `background-position:right 14px center; background-size:12px 12px; background-repeat:no-repeat`.
- 글자가 화살표와 겹치지 않게 `padding-right:38px`(화살표 12px + 양쪽 여백)를 준다. 왼쪽 padding은 14~16px.
- select에 `background:` shorthand를 다시 쓰면 화살표가 사라진다. 배경색은 `background-color`로만 바꾼다 (hover, 변형 class 포함).
- chevron은 stroke 1.6px, 색은 본문 글자색. data URI 안의 `#`은 `%23`으로 쓴다.
  ```css
  select{appearance:none; -webkit-appearance:none; padding:7px 38px 7px 16px; border-radius:9999px;
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath d='M2.5 4.5 6 8l3.5-3.5' fill='none' stroke='%23000' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
    background-repeat:no-repeat; background-position:right 14px center; background-size:12px 12px}
  ```
- 생성 후 self-check: `<select>`가 있으면 `appearance:none`과 `background-position:right 14px`가 있는지 grep하고, 스크린샷에서 화살표가 모서리 곡선 안쪽에 있는지 본다.

## No-Argument Mode (인자 없이 호출 시)

인자 없이 `/design2html`만 호출하면, 아래 리스트를 **테마별로 묶어** 보여주고 사용자에게 선택을 요청한다:

```
Available design styles:

◻ WHITE / LIGHT theme
   1. openai         — Blank canvas, pure white
   2. apple          — Gallery-white, poster-scale headlines
   3. ease-health    — Calm clinical, green-blue
   4. attio          — Precision toolkit, serif-sans
   5. ui             — Monochromatic blueprint
   6. look-inc       — Editorial, black-white serif
   7. mono           — Swiss editorial grid, black & white
   8. sequence       — Editorial finance, violet annotation
   9. parker-studio  — Scrapbook-chic, sage green
  10. panxo          — Data terminal, warm ink

◼ DARK theme
  11. mercury        — Dark command center, violet-blue accent

Pick a number or name (or pass a custom .md path):
```

사용자가 번호, 이름, 또는 경로를 응답하면 해당 스펙으로 Workflow를 시작한다.

### Theme-only 요청 시 역제안 (MANDATORY)

사용자가 **구체적 스펙 없이 테마만** 말하면 (예: "화이트 테마로 해줘", "white theme",
"라이트로", "다크 테마", "dark") 바로 생성하지 말고, 해당 테마의 스펙들을 **역제안**하고
하나를 고르게 한다. 절대 임의로 하나를 골라 진행하지 말 것.

- **"화이트/라이트 테마"** 요청 → 아래로 역제안:
  ```
  화이트 테마는 10종 있어요. 결 따라 추천하면:

  · 미니멀/제품 → openai (순백 캔버스) · apple (갤러리 화이트, 포스터급 헤드라인)
  · 깔끔한 툴/대시보드 → attio (정밀 툴킷) · ui (모노크롬 블루프린트)
  · 에디토리얼/타이포 → look-inc · mono (스위스 그리드 흑백) · sequence (바이올렛 포인트)
  · 따뜻함/개성 → ease-health (그린-블루 클리닉) · parker-studio (세이지 스크랩북) · panxo (데이터 터미널)

  어떤 결이 좋아요? (이름이나 번호로 골라주세요)
  ```
- **"다크 테마"** 요청 → 현재 다크는 `mercury` 하나뿐임을 솔직히 알리고 역제안:
  ```
  지금 번들된 다크 테마 스펙은 mercury (다크 커맨드 센터, 바이올렛-블루 액센트) 하나예요.
  이걸로 진행할까요? 아니면 라이트 스펙(mono/apple 등)을 다크로 변형해 만들까요?
  ```
- 사용자가 결(미니멀/에디토리얼/따뜻함 등)이나 용도(랜딩/대시보드/포트폴리오)를 같이 말하면,
  그 결에 맞는 후보 2~3개로 좁혀 역제안한다.
- 역제안 후 사용자가 스펙을 확정하면 그때 `--content` / `--lang`을 물어보고 Workflow 시작.

추가로 콘텐츠 주제(`--content`)와 언어(`--lang`)도 이 시점에 물어본다:
- "어떤 내용으로 만들까? (예: AI 연구자 소개, SaaS 랜딩페이지, 포트폴리오)"
- 답변 없으면 기본값: 디자인 시스템 소개 페이지, 한국어

## Built-in Design Specs

`~/.claude/skills/design2html/specs/`에 11개 디자인 스펙이 번들되어 있다.
이름만으로 바로 사용 가능 (경로 불필요):

| 이름 | 테마 | 스타일 | 파일 |
|------|------|--------|------|
| `openai` | ◻ light | Blank canvas, pure white | `specs/openai.md` |
| `apple` | ◻ light | Gallery-white, poster-scale headlines | `specs/apple.md` |
| `ease-health` | ◻ light | Calm clinical, green-blue | `specs/ease-health.md` |
| `attio` | ◻ light | Precision toolkit, serif-sans | `specs/attio.md` |
| `ui` | ◻ light | Monochromatic blueprint | `specs/ui.md` |
| `look-inc` | ◻ light | Editorial, black-white serif | `specs/look-inc.md` |
| `mono` | ◻ light | Swiss editorial grid, black & white | `specs/mono.md` |
| `sequence` | ◻ light | Editorial finance, violet annotation | `specs/sequence.md` |
| `parker-studio` | ◻ light | Scrapbook-chic, sage green | `specs/parker-studio.md` |
| `panxo` | ◻ light | Data terminal, warm ink | `specs/panxo.md` |
| `mercury` | ◼ dark | Dark command center, violet-blue accent | `specs/mercury.md` |

> 테마는 각 스펙 MD의 `**Theme:**` 필드 기준. 현재 dark는 `mercury` 1종뿐이며,
> 나머지 10종은 모두 light. 새 스펙 추가 시 이 표와 No-Argument Mode 리스트를 함께 갱신.

### Spec Resolution 순서

1. Built-in 이름 매칭: `ease-health` -> `~/.claude/skills/design2html/specs/ease-health.md`
2. 절대 경로: `/path/to/custom-spec.md`
3. 현재 디렉토리 상대 경로: `./my-spec.md`

새 스펙 추가: `specs/` 폴더에 MD 파일 복사하면 자동으로 이름 사용 가능.

## Workflow

### 1. Design Spec 파싱

MD 파일에서 다음 섹션을 추출:

| 섹션 | 추출 대상 |
|------|----------|
| `## Tokens — Colors` | 색상명, hex, CSS token, role |
| `## Tokens — Typography` | 폰트명, substitute, weights, sizes, line-height, letter-spacing, OpenType features |
| `### Type Scale` | role별 size/leading/tracking/token |
| `## Tokens — Spacing & Shapes` | spacing scale, border-radius, shadows, layout values |
| `## Components` | 컴포넌트명, role, 구체적 스타일 설명 |
| `## Surfaces` | surface level별 색상·용도 |
| `## Do's and Don'ts` | 필수/금지 규칙 |
| `## Layout` | 레이아웃 패턴 (max-width, section gap, hero 구조 등) |
| `## Agent Prompt Guide` | Quick Color Reference, Example Component Prompts |
| `### CSS Custom Properties` | `:root` 블록 전체 |
| `## Imagery` | 이미지 스타일 가이드 |

### 2. Font Resolution

MD의 각 폰트에서 **Substitute** 필드를 확인:
- Google Fonts에 substitute가 있으면 → **woff2를 내려받아 base64 embed** (CDN `<link>` 금지, Standalone 규칙)
- substitute가 system font면 → system font stack 사용
- substitute 없으면 → 원본 폰트명 + generic fallback

```bash
# woff2 URL 추출 (Chrome UA 필수) 후 다운로드 → base64 @font-face로 embed
curl -s -A "Mozilla/5.0 ... Chrome/120.0" "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap"
# variable font면 latin subset 1파일로 전체 weight 범위 커버: font-weight:100 900
```

```css
@font-face{font-family:'Inter';font-style:normal;font-weight:100 900;font-display:swap;src:url(data:font/woff2;base64,...) format('woff2')}
--font-suisseintl: 'Inter', 'Suisseintl', sans-serif; /* substitute 먼저, 원본 뒤에 */
```

### 3. HTML 생성 규칙

#### 구조

```
<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{Brand Name} — Design Showcase</title>
  <!-- Google Fonts -->
  <!-- CSS Custom Properties from spec -->
  <style>...</style>
</head>
<body>
  <nav>...</nav>
  <section class="hero">...</section>
  <section class="colors">...</section>
  <section class="typography">...</section>
  <section class="components">...</section>
  <section class="surfaces">...</section>
  <footer>...</footer>
</body>
</html>
```

#### 필수 섹션

1. **Navigation Bar** — MD의 Layout 섹션에 기술된 nav 스타일 반영. 브랜드명 + 샘플 링크 2-3개 + primary CTA 버튼
2. **Hero Section** — MD의 Layout/Agent Prompt Guide에 기술된 hero 패턴. 대형 헤드라인(display font) + 서브텍스트(body font) + CTA 버튼(들)
3. **Color Palette** — 모든 토큰 색상을 swatches로 표시. 각 swatch에 이름, hex, token명 표기
4. **Typography Showcase** — 각 폰트 패밀리를 Type Scale의 모든 단계로 표시. 실제 텍스트 샘플 포함
5. **Component Gallery** — MD의 Components 섹션에 정의된 모든 컴포넌트를 실제 렌더링. 각 컴포넌트 옆에 이름과 role 표기
6. **Surfaces** — surface level별 카드를 중첩하여 depth 표현
7. **Footer** — 브랜드명 + "Design System Showcase" + 생성 날짜

#### CSS 규칙

- MD의 `### CSS Custom Properties` 블록을 **그대로** `:root`에 삽입
- 모든 스타일링은 CSS custom properties를 통해 적용 (하드코딩 금지)
- `Do's and Don'ts`의 규칙을 엄격히 준수
- Spacing, border-radius, shadow 값은 반드시 토큰 사용
- 반응형: 모바일 (< 768px)에서 1-column, 데스크탑에서 spec대로

#### 컨텐츠 규칙

- `--content` 옵션이 있으면 해당 주제로 샘플 텍스트 생성 (e.g., `--content "AI SaaS product"`)
- 없으면 디자인 시스템 자체를 소개하는 텍스트 사용
- `--lang ko`면 한국어, `en`이면 영어 (기본: ko)
- 텍스트는 자연스럽고 실제 사이트같아야 함 — lorem ipsum 금지

### 4. Quality Checklist (생성 후 자체 검증)

생성된 HTML을 다음 체크리스트로 검증:

- [ ] 모든 색상이 CSS custom property로 참조되는가 (하드코딩 없음)
- [ ] 모든 폰트가 로드되고 적용되는가
- [ ] Type Scale의 모든 단계가 showcase에 포함되었는가
- [ ] Components 섹션의 모든 컴포넌트가 렌더링되었는가
- [ ] Do's 규칙을 모두 따르는가
- [ ] Don'ts 규칙을 하나도 위반하지 않는가
- [ ] Border-radius 값이 spec과 일치하는가
- [ ] Spacing 값이 spec과 일치하는가
- [ ] Shadow 값이 spec과 일치하는가 (있는 경우)
- [ ] Hero 레이아웃이 spec의 Layout 섹션과 일치하는가
- [ ] 반응형 동작하는가
- [ ] 가장 작은 텍스트가 13.5px 이상인가 (meta/label/caption/facet/footer 포함, **12px·12.5px·11px 등 13.5px 미만 폰트 전무**)
- [ ] 회색·보조 텍스트가 충분히 진한가 (흰 배경 대비 ≥4.5:1, `#9aa3af`·`#b5bdc9` 류 연회색을 콘텐츠 텍스트에 쓰지 않음 — placeholder/disabled/pending만 예외)
- [ ] 한글이 `word-break:keep-all`로 어절 단위 줄바꿈되는가 (글자 단위로 끊기지 않음) — `body`에 규칙 존재 확인
- [ ] 표/카드 등 한글 컨테이너에 `white-space:nowrap`으로 인한 가로 잘림이 없는가
- [ ] **가로 스크롤 0**: 1440/1280/1024px에서 `scrollWidth <= innerWidth`, CSS에 `overflow-x:auto|scroll` 없음 (wrap/축소로 해결)
- [ ] **완전 standalone**: 이미지·폰트·JSON 전부 embed, 네트워크 차단 상태에서 렌더 정상 (`document.fonts.check` + `naturalWidth>0`)
- [ ] 출력 파일명이 ASCII인가 (한글 파일명 금지)

### 5. Output

- 파일명: `{brand-name}-showcase.html` (MD 파일의 `# Title`에서 추출, kebab-case)
- **파일명은 반드시 ASCII(영문/숫자/하이픈)로 작성** — 한글 파일명은 macOS·Google Drive에서 NFD 자모로 분해되어 `file://` URL이 `%E1%84%83…` 같은 깨진 문자열이 된다. 제목이 한글이면 로마자화 또는 영문 번역으로 ASCII 파일명을 만든다 (예: `강의 계획표` → `teaching-plan.html`). `<title>` 태그 안의 한글은 그대로 두어도 됨 (브라우저 탭에 정상 표시)
- 위치: design spec MD와 같은 디렉토리
- 단일 파일, **외부 의존 0** (이미지·폰트·데이터 전부 embed — Standalone 규칙 참조)

## 사용 예시

```
/design2html ease-health.md
/design2html panxo.md --content "AI analytics platform"
/design2html attio.md --content "CRM product" --lang en
```

## Post-Generation Pipeline (기존 스킬 연계)

HTML 생성 후, 기존 스킬들을 순서대로 호출해서 품질을 올린다.

### Step A: `/impeccable audit` — 기술 품질 점검

생성된 HTML 파일을 대상으로 `/impeccable audit` 호출.
- a11y (접근성), 반응형, 성능, anti-pattern 체크
- 점수화된 기술 리포트 수령
- CRITICAL/HIGH 이슈가 있으면 즉시 수정

### Step B: `/impeccable critique` — UX 디자인 평가

`/impeccable critique` 호출.
- Nielsen 10 heuristics 기반 UX 점수
- 5 persona 테스트 (power user, first-timer, a11y, stress, mobile)
- AI slop 탐지 (generic 느낌 제거)
- 디자인 피드백에 따라 수정

### Step C: `/impeccable polish` — 마감 디테일

`/impeccable polish` 호출.
- 정렬, 간격, 미세 디테일 최종 점검
- hover transition, cursor style, focus indicator
- orphan/widow 텍스트, 아이콘 정렬

### Step D: Self-audit — Spec Compliance 최종 확인

`/impeccable`과 별개로, design spec MD 대비 자체 검증 수행:

| 검사 항목 | 방법 |
|----------|------|
| Colors | CSS `:root`의 모든 color token이 spec과 일치하는지, 하드코딩 hex 없는지 |
| Typography | font-family, weight, size, line-height, letter-spacing, OpenType features 일치 |
| Spacing | border-radius, padding, gap, section-gap 값 일치 |
| Components | spec에 정의된 모든 컴포넌트가 HTML에 렌더링됐는지 |
| Do's/Don'ts | spec의 Do 항목 준수, Don't 항목 미위반 |
| Surfaces | surface level별 색상 일치 |

불일치 발견 시 수정 후 재검증.

### Step E: Playwright Screenshot + Visual Verification

HTML 완성 후 Playwright로 스크린샷을 찍어 시각적으로 확인한다.

**Desktop 캡처:**
```bash
npx playwright screenshot --viewport-size="1280,800" --full-page "file://<absolute-path-url-encoded>" "<output>.png"
```

**Mobile 캡처 (선택):**
```bash
npx playwright screenshot --viewport-size="375,812" --full-page "file://<absolute-path-url-encoded>" "<output>-mobile.png"
```

- URL의 공백은 `%20`으로 인코딩할 것
- output 파일명은 HTML과 동일하게 `.png` 확장자
- 캡처 후 `Read` 도구로 PNG를 열어 시각 검증 수행
- 검증 항목: 레이아웃 깨짐, 폰트 미로드, 색상 이상, overflow, 요소 겹침
- 문제 발견 시 HTML 수정 후 재캡처

## Full Pipeline 요약

```
/design2html spec.md
  1. Spec 파싱 + Font resolution
  2. HTML 생성
  3. Self-checklist 검증
  4. /impeccable audit    → 기술 품질
  5. /impeccable critique → UX 디자인
  6. /impeccable polish   → 마감 디테일
  7. Self-audit           → Spec compliance 최종 확인
  8. Playwright screenshot → 시각 검증 (desktop + optional mobile)
```

`--quick` 플래그: step 4-7 생략, self-checklist + screenshot만 수행.
`--full` 플래그 (기본): 전체 파이프라인 실행.
`--no-screenshot` 플래그: step 8 생략.

## 사용 가능한 기존 스킬 맵

| 상황 | 호출할 스킬 |
|------|-----------|
| 기술 감사 (a11y, perf, responsive) | `/impeccable audit` |
| UX 디자인 평가 | `/impeccable critique` |
| 마감 디테일 점검 | `/impeccable polish` |
| 색상 문제 | `/impeccable colorize` |
| 타이포 문제 | `/impeccable typeset` |
| 레이아웃/정렬 문제 | `/impeccable arrange` |
| 애니메이션 추가 | `/impeccable animate` |
| AI 슬롭 제거 | `/impeccable critique` (AI slop test 포함) |
| 반응형 문제 | `/impeccable adapt` |
| 전체 디자인 리뷰 | `/impeccable audit` + `/impeccable critique` |
