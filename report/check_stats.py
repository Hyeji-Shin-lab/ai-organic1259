import re

with open('report/report.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

text_chars = 0
table_rows = 0
figure_count = 0

for line in lines:
    t = line.strip()
    if t.startswith('!['):
        figure_count += 1
        continue
    if t.startswith('|'):
        if not re.fullmatch(r'[\s:|-]+\|?', t):
            table_rows += 1
        continue
    text_chars += len(line)

pages = text_chars / 1700 + figure_count * 0.34 + table_rows * 0.078
estimated_pages = max(1, round(pages + 0.5))

print('=== 분량 통계 ===')
print(f'본문: {text_chars:,}자 → 약 {text_chars/1700:.1f}쪽')
print(f'표: {table_rows}행 → 약 {table_rows*0.078:.1f}쪽')
print(f'그림: {figure_count}장 → 약 {figure_count*0.34:.1f}쪽')
print(f'예상 쪽수: 약 {estimated_pages}쪽')
print(f'상한: 20쪽')
print(f'초과 여부: {"초과" if estimated_pages > 20 else "정상"}')

if estimated_pages > 20:
    over = estimated_pages - 20
    print(f'\n초과 분량: 약 {over}쪽')
    print('줄일 방법:')
    print(f'  - 표에서 {round(over/0.078)}행 축소, 또는')
    print(f'  - 본문에서 {round(over*1700):,}자 축소')
