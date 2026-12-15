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
    elif t.startswith('|'):
        if not re.fullmatch(r'[\s:|-]+\|?', t):
            table_rows += 1
    else:
        text_chars += len(line)

pages = text_chars / 1700 + figure_count * 0.34 + table_rows * 0.078
estimated_pages = max(1, round(pages + 0.5))

print('=== Final Stats ===')
print(f'Text: {text_chars} chars -> {text_chars/1700:.1f} pages')
print(f'Tables: {table_rows} rows -> {table_rows*0.078:.1f} pages')
print(f'Figures: {figure_count} -> {figure_count*0.34:.1f} pages')
print(f'Estimated pages: {estimated_pages}')
print()
print('BRIEF targets: <=20 pages, <=85 table rows, 11 figures')
print(f'Table rows: {table_rows} (target 85) -> {"OK" if table_rows <= 85 else "OVER by " + str(table_rows-85)}')
print(f'Figures: {figure_count} (target 11) -> {"OK" if figure_count == 11 else "SHORT by " + str(11-figure_count)}')
print(f'Pages: {estimated_pages} (target 20) -> {"OK" if estimated_pages <= 20 else "OVER by " + str(estimated_pages-20)}')
