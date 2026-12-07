# -*- coding: utf-8 -*-
"""v59 새 봉인 블라인드 표본 (2026-12-07)
- 원문: 《滴天髓闡微》(任鐵樵 疏) zh.wikisource.org — v56 150기·v57 119기·자평진전 91기·
        v58 특수격 23기와 간지 중복 0인 12기둥 블록(명조 4 + 대운 8)만 골랐다.
- 라벨은 원문 문장이 그 명조를 직접 가리키는 것(일간·월지·투출 간지가 문장과 일치)만 적었다.
  근거 문장(basis)을 함께 남겨 제3자가 원문에서 확인할 수 있게 했다.
- 지지 육합화 사례: 원문이 '巳申合亦化傷官', '卯亥寅亥拱合'처럼 두 지지를 직접 적은 명조만 넣었다.
- 이 파일은 v59 엔진을 확정하기 전에 만들고 SHA-256으로 봉인한다. 평가는 엔진 확정 후 1회만 한다.
"""
import json, hashlib, pathlib

S = '《滴天髓闡微》(任鐵樵 疏) — zh.wikisource.org'
# (pillars, section, labels, basis)
C = [
 ('甲寅壬申癸巳癸亥','八、地支', {'strength':{'label':'신약'},'yongsin':{'label':'fire'}}, '秋水通源，金當令，水重重，木囚逢冲…用神必在巳火'),
 ('壬午己酉甲申甲子','九、干支總論', {'strength':{'label':'신약'},'yongsin':{'label':'water'}}, '官殺當權…煞印相生，木凋金旺，印星爲用'),
 ('甲寅乙亥乙卯癸未','十一、方局', {'strength':{'label':'극신강'},'special':{'label':'전왕격','grade':'성립'}}, '此木局全…四柱無金，其勢從强'),
 ('丁丑癸卯乙卯己卯','十二、八格', {'strength':{'label':'극신강'}}, '生于卯月卯時，旺之極矣，最喜丁火獨發，泄其精英'),
 ('丁亥癸丑甲子辛未','十二、八格', {'strength':{'label':'중화'}}, '日元生于丑月，支類北方…又水勢乘權，不能冲丑，正得中和之象'),
 ('甲辰丁卯甲子戊辰','十七、衰旺', {'strength':{'label':'신강'},'yongsin':{'label':'fire'}}, '木太旺者似金也，以丁火爲用'),
 ('辛巳甲午癸卯癸亥','十八、中和', {'strength':{'label':'중화'}}, '日元生于亥時…體用不傷，中和純粹'),
 ('壬戌戊申庚寅丙戌','二十七、剛柔', {'strength':{'label':'극신강'},'yongsin':{'label':'fire'}}, '庚金生于七月，支類土金，旺之極矣…時透丙火…必以丙火爲用'),
 ('癸巳壬戌壬午壬寅','三十四、坎離', {'strength':{'label':'신약'}}, '日元生于戌月，支會火局，年支坐巳…必須金運以解之'),
 ('甲子丙寅戊寅己未','五、何知章', {'strength':{'label':'신약'},'yongsin':{'label':'fire'}}, '春初土虚，殺旺逢財，以丙火爲用'),
 ('戊戌己未丙辰戊戌','六、女命章', {'special':{'label':'종아격','grade':'성립'}}, '滿局傷官，五行無木，印星不現，格成順局'),
 ('戊午乙丑戊戌丙辰','六、女命章', {'strength':{'label':'신강'}}, '戊土生于丑月，土旺用事，木正凋枯'),
 ('丁丑壬子辛巳丙申','六、女命章', {'jihaphwa':{'pair':'巳申','label':'성립'}}, '丙火官星得祿于日支…且巳申合亦化傷官'),
 ('戊子戊午癸酉戊午','六、女命章', {'strength':{'label':'신약'}}, '癸水生于午月，財官並旺，坐下印綬，年支坐祿'),
 ('丁巳戊申癸丑乙卯','六、女命章', {'strength':{'label':'신강'}}, '官星食神坐祿，印綬當令逢生…印綬當令，足以扶身'),
 ('己巳癸酉壬辰甲辰','六、女命章', {'strength':{'label':'신강'}}, '秋水通源，印星秉令，官殺雖旺，制化合宜'),
 ('庚辰戊寅乙酉壬午','六、女命章', {'strength':{'label':'신약'}}, '乙木生于春初，木嫩金堅，最喜午時制殺衛身'),
 ('辛丑辛卯丙子癸巳','六、女命章', {'strength':{'label':'중화'}}, '丙火生于仲春，火相木旺之時，正得中和之象'),
 ('己酉辛未戊辰壬戌','六、女命章', {'strength':{'label':'신강'}}, '土榮夏令，逢金吐秀，更喜無木，富貴之造也'),
 ('戊寅甲寅丁未辛丑','六、女命章', {'strength':{'label':'신강'}}, '丁火生于春令，印綬太重'),
 ('甲午丙寅乙卯己卯','六、女命章', {'strength':{'label':'극신강'}}, '旺木逢火，通明之象，妙在金水全無'),
 ('庚寅戊子甲寅丙寅','十一、閑神', {'strength':{'label':'신강'},'yongsin':{'label':'fire'}}, '甲木生于子月…旺印生身，支坐三寅…時干丙火清透…而爲用'),
 ('己亥戊辰甲寅辛未','十七、反局', {'strength':{'label':'중화'}}, '甲木生于季春，木有餘氣，坐下印綬，中和之象'),
 ('癸亥甲子戊戌癸丑','十七、反局', {'strength':{'label':'신약'}}, '戊日元，生于子月亥年…財勢太旺，物極必反'),
 ('戊子庚申壬寅辛丑','十九、合局', {'strength':{'label':'신강'},'yongsin':{'label':'wood'}}, '秋水通源，重重印綬…只得順水之性，以寅木爲用'),
 ('癸卯乙卯甲寅辛未','二十一、臣象', {'strength':{'label':'극신강'},'yongsin':{'label':'water'}}, '甲日元，年月皆卯，又透乙癸…當存君之子，以癸水爲用'),
 ('戊午甲寅乙卯己卯','二十二、母象', {'strength':{'label':'극신강'}}, '乙日元，生于寅月卯時，滿盤皆木，只有年支午火'),
 ('癸卯丙辰甲寅乙亥','二十二、母象', {'strength':{'label':'극신강'}}, '甲日元，生于季春，支類東方，一點丙火虚露'),
 ('癸亥乙卯甲寅乙亥','二十三、子象', {'strength':{'label':'극신강'},'jihaphwa':{'pair':'寅亥','label':'성립'}}, '卯亥寅亥拱合，滿局皆木'),
 ('己丑丙寅甲子戊辰','二十四、性情', {'strength':{'label':'중화'}}, '甲日元，生于孟春，木當令而不太過，火居相位不烈'),
 ('丙戌甲午丙午己丑','二十四、性情', {'strength':{'label':'극신강'}}, '丙日元，生于午月，年月又逢甲丙，猛烈極矣'),
 ('癸未癸亥壬子戊申','二十四、性情', {'strength':{'label':'극신강'},'special':{'label':'전왕격','grade':'성립'}}, '壬日元，生于亥月申時，年月兩透癸水，只可順其勢，不可逆其流'),
 ('丙戌甲午甲申丙寅','二十四、性情', {'strength':{'label':'신약'}}, '甲日元，生于午月，兩透丙火，支會火局，木奔南方…柔软極矣'),
 ('丙寅甲午丙午己丑','二十四、性情', {'strength':{'label':'극신강'},'special':{'label':'전왕격','grade':'성립'}}, '丙日元，生于午月寅年，年月又透甲丙，其焚烈炎上之勢，不可遏也'),
 ('己亥丙寅甲寅壬申','二十四、性情', {'strength':{'label':'신강'}}, '甲日元，生于寅月，木旺得丙火透出，順生之機'),
 ('壬子辛亥甲寅甲子','二十四、性情', {'strength':{'label':'신강'}}, '甲日元，生于亥月，水旺木堅，旺之極矣…從其旺神'),
 ('壬寅辛亥甲寅己巳','二十四、性情', {'strength':{'label':'신강'}}, '甲日元，生于寅年亥月，辛金顺水，不逆木性'),
 ('戊戌丁巳甲寅己巳','二十四、性情', {'strength':{'label':'극신약'},'special':{'label':'종격','grade':'성립'}}, '雖坐祿支，其精泄盡，火旺木焚…此衰極從弱之理'),
 ('癸未庚申甲申乙亥','二十六、出身', {'strength':{'label':'신약'}}, '甲日元，生于孟秋，庚金兩坐祿旺…殺勢太旺，日主虚弱'),
 ('癸未乙卯丙午丁酉','二十六、出身', {'strength':{'label':'신강'}}, '丙日元，生于卯月，局中木火兩旺，官坐傷位'),
 ('庚戌壬午丙子壬辰','二十七、地位', {'strength':{'label':'신약'},'yongsin':{'label':'fire'}}, '丙日元，月時兩透壬水，日主三面受敵…金賴午火旺刃當權爲用'),
 ('己巳戊辰甲子辛未','二十七、地位', {'strength':{'label':'중화'}}, '甲日元，生于季春，木有餘氣。坐下印綬，官星清透'),
 ('乙酉丙戌癸酉丁巳','二十七、地位', {'strength':{'label':'신강'}}, '癸日元，生于戌月，地支官印相生'),
 ('甲申戊辰戊子戊午','二十七、地位', {'strength':{'label':'신강'}}, '戊日元，生于辰月午時，天干三戊，旺可知矣'),
 ('癸巳甲子壬子庚戌','二十七、地位', {'strength':{'label':'극신강'}}, '壬日元，生于仲冬，天干又透庚癸，其勢泛滥'),
 ('戊子乙卯丙寅丁酉','二十八、歲運', {'strength':{'label':'신강'}}, '丙日元，生于卯月，木火工旺，土金皆傷'),
 ('己酉乙亥丙寅戊子','五、何知章', {'jihaphwa':{'pair':'寅亥','label':'성립'}}, '以酉金爲源頭，生亥水，亥水合寅而生丙'),
]
out = []
for i, (p, sec, labels, basis) in enumerate(C, start=1):
    ps = [p[j:j+2] for j in range(0, 8, 2)]
    out.append({'no': i, 'key': p, 'pillars': ps, 'section': sec, 'labels': labels, 'basis': basis, 'source': S})
P = pathlib.Path('/workspace/darak-saju/unse/v59/verify/blind-classics-new-v59.json')
P.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
h = hashlib.sha256(P.read_bytes()).hexdigest()
(pathlib.Path(str(P) + '.sha256')).write_text(h + '  ' + P.name + '\n', encoding='utf-8')
print('charts', len(out), 'sha256', h)
from collections import Counter
print('strength', Counter(x['labels'].get('strength',{}).get('label') for x in out if 'strength' in x['labels']))
print('yongsin', Counter(x['labels']['yongsin']['label'] for x in out if 'yongsin' in x['labels']))
print('special', Counter(x['labels']['special']['label'] for x in out if 'special' in x['labels']))
print('jihaphwa', [x['labels']['jihaphwa'] for x in out if 'jihaphwa' in x['labels']])
