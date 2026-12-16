#!/usr/bin/env python3
"""AI 과외쌤 독립 PWA용 정적 데이터 생성기.

원본(패스코드 스캔 OCR 정제본) JSON을 읽어 과목별 data/<id>.json 과
data/index.json 을 만든다.
"""
import json
import os
import re

BASE = 'downloads/scan-ocr/out/'
OUT = 'work/ai-tutor/data'

SPEC = [
    {
        'id': 'deriv', 'name': '파생', 'full': '파생상품투자권유자문인력',
        'date': '2026-12-20',
        'subjects': ['파생상품 I', '파생상품 II', '리스크관리·직무윤리', '파생상품법규'],
        'files': [
            ('passcode_deriv_mock_v2_full.json', 'mock'),
            ('passcode_deriv_mock_v2_supplement.json', 'applied'),
            ('passcode_deriv_ox_v2_full.json', 'ox'),
            ('passcode_deriv_ox_v2_supplement.json', 'ox'),
        ],
    },
    {
        'id': 'sec', 'name': '증권', 'full': '증권투자권유자문인력',
        'date': '',
        'subjects': ['증권분석 및 증권시장', '금융상품 및 직무윤리', '법규 및 세제'],
        'files': [
            ('passcode_sec_mock.json', 'mock'),
            ('passcode_sec_ox.json', 'ox'),
        ],
    },
    {
        'id': 'fund', 'name': '펀드', 'full': '펀드투자권유자문인력',
        'date': '',
        'subjects': ['펀드일반', '파생상품펀드', '부동산펀드'],
        'files': [
            ('passcode_fund_mock.json', 'mock'),
            ('passcode_fund_ox_v2_full.json', 'ox'),
        ],
    },
]


def round_of(qid):
    m = re.search(r'-m(\d+)-', qid)
    return int(m.group(1)) if m else 0


def clean(s):
    if not isinstance(s, str):
        return ''
    s = s.replace('\u00a0', ' ')
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\s*\n\s*', ' ', s)
    return s.strip()


def main():
    os.makedirs(OUT, exist_ok=True)
    index = {'exams': [], 'total': 0, 'built': 'passcode-ocr'}
    for spec in SPEC:
        seen = set()
        questions = []
        rounds = {}
        ox = []
        applied = []
        for fn, kind in spec['files']:
            path = BASE + fn
            if not os.path.exists(path):
                raise SystemExit('missing ' + path)
            data = json.load(open(path, encoding='utf-8'))
            arr = data['questions'] if isinstance(data, dict) else data
            for q in arr:
                qid = q['id']
                if qid in seen:
                    continue
                seen.add(qid)
                choices = [clean(c) for c in q.get('ch', [])]
                if len(choices) < 2:
                    continue
                item = {
                    'id': qid,
                    'k': clean(q.get('k', '')),
                    'q': clean(q.get('q', '')),
                    'ch': choices,
                    'a': int(q.get('a', 0)),
                    'e': clean(q.get('e', '')),
                    'pt': clean(q.get('pt', '')),
                    's': int(q.get('s', 0) or 0),
                    't': q.get('t', '4'),
                    'src': q.get('src', ''),
                }
                if not item['q']:
                    continue
                if not item['e']:
                    item['e'] = '이 문항은 원본에 해설이 없어요.'
                questions.append(item)
                if kind == 'ox':
                    ox.append(qid)
                elif kind == 'applied':
                    applied.append(qid)
                else:
                    rounds.setdefault(round_of(qid), []).append(qid)

        pos = {q['id']: i for i, q in enumerate(questions)}
        sets = []
        for r in sorted(rounds):
            sets.append({
                'id': 'm%d' % r, 'label': '%d회 모의고사' % r, 'type': 'mock',
                'ids': [pos[x] for x in rounds[r]],
            })
        if applied:
            sets.append({'id': 'applied', 'label': '응용 4지선다', 'type': 'applied',
                         'ids': [pos[x] for x in applied]})
        if ox:
            sets.append({'id': 'ox', 'label': '특별부록 O/X', 'type': 'ox',
                         'ids': [pos[x] for x in ox]})

        payload = {
            'id': spec['id'], 'name': spec['name'], 'full': spec['full'],
            'date': spec['date'], 'subjects': spec['subjects'],
            'sets': sets, 'questions': questions,
        }
        out = os.path.join(OUT, spec['id'] + '.json')
        with open(out, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, separators=(',', ':'))
        counts = {s['id']: len(s['ids']) for s in sets}
        print(spec['id'], len(questions), counts, os.path.getsize(out), 'bytes')
        index['exams'].append({
            'id': spec['id'], 'name': spec['name'], 'full': spec['full'],
            'date': spec['date'], 'subjects': spec['subjects'],
            'count': len(questions),
            'oxCount': len(ox),
            'sets': [{'id': s['id'], 'label': s['label'], 'type': s['type'],
                      'n': len(s['ids'])} for s in sets],
        })
        index['total'] += len(questions)
    with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, separators=(',', ':'))
    print('TOTAL', index['total'])


if __name__ == '__main__':
    main()
