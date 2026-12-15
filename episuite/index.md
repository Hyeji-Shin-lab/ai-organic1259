# EPI Suite 입력 분자 목록

`episuite_input.txt` 의 줄 번호가 아래 표의 줄 번호와 같다.
EPI Suite 는 출력에서 SMILES 표기를 바꾸므로, 결과는 반드시
줄 순서로 연결해야 한다(`parse_episuite.py` 가 처리한다).

| 줄 | 분자 | SMILES | 반응 유형 | 관련 단계 |
|---|---|---|---|---|
| 1 | mol_01 | `Cc1ccc(N)nc1` | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | abemaciclib_r2_s2 |
| 2 | mol_02 | `Clc1ncc(F)c(Cl)n1` | Suzuki–Miyaura 크로스 커플링 | abemaciclib-literature_r1_s1 |
| 3 | mol_03 | `Brc1ccccc1-c1nnn[nH]1` | Suzuki–Miyaura 크로스 커플링 | losartan_r1_s2 |
| 4 | mol_04 | `CCN1CCN(Cc2ccc(N)nc2)CC1` | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | abemaciclib-literature_r1_s3 |
| 5 | mol_05 | `OB(O)c1ccccc1-c1nnn[nH]1` | Suzuki–Miyaura 크로스 커플링 | losartan_r2_s2, losartan_r3_s2 |
| 6 | mol_06 | `CCN1CCN(Cc2ccc(Br)nc2)CC1` | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | abemaciclib_r1_s6, abemaciclib_r3_s7 |
| 7 | mol_07 | `CCCCc1nc(Cl)c(CO)n1Cc1ccc(Br)cc1` | Suzuki–Miyaura 크로스 커플링 | losartan_r2_s2, losartan_r3_s2 |
| 8 | mol_08 | `CCCCc1nc(Cl)c(CO)n1Cc1ccc(B(O)O)cc1` | Suzuki–Miyaura 크로스 커플링 | losartan_r1_s2 |
| 9 | mol_09 | `Cc1nc2c(F)cc(-c3nc(Cl)ncc3F)cc2[nH]1` | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | abemaciclib_r2_s2 |
| 10 | mol_10 | `Cc1nc2c(F)cc(-c3nc(N)ncc3F)cc2n1C(C)C` | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | abemaciclib_r1_s6, abemaciclib_r3_s7 |
| 11 | mol_11 | `Clc1ncc(F)c(-c2cc(F)c3nc(C)n(C(C)C)c3c2)n1` | Suzuki–Miyaura 크로스 커플링 | abemaciclib-literature_r1_s1, abemaciclib-literature_r1_s3 |
| 12 | mol_12 | `CC1(C)OB(c2cc(F)c3nc(C)n(C(C)C)c3c2)OC1(C)C` | Suzuki–Miyaura 크로스 커플링 | abemaciclib-literature_r1_s1 |
