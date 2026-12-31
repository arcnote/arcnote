"""巻ごとのページ（2026-11-02 編者。編集方針 4「ページの形」）。
一つの data/<書>/ に巻（juans）を持つ書を、build のときに巻ごとのページ <書>-<巻>.html に分ける。
巻の名（gengi・jo・1 など）は段ID（<書>-<巻>-NN）から取る。書全体の一覧ページは <書>.html（build.py の series_page）。"""

# 分ける書（data は一つのまま。段IDはすでに <書>-<巻>-NN の形）
SPLIT = ['daikyo', 'anjinketsujosho', 'kudensho', 'kangyosho', 'byodogakukyo', 'shogongyo', 'daiamidakyo', 'nyoraie', 'ronchu', 'anrakushu', 'hojisan', 'jodoshinyosho', 'hajakenshosho', 'rennyogoichidaikikigaki', 'kuzenkikigaki', 'chogaigobunsho', 'godensho', 'shomyoden', 'hokekyo', 'hekiganroku', 'zaijarin']


VOLNAME = {'jo': '巻上', 'chu': '巻中', 'ge': '巻下', 'hon': '本', 'matsu': '末', 'fu': '附', 'nenki': '年紀', 'minen': '年紀未詳', 'shosoku': '消息・請取書など', 'gi': '真偽未定'}  # 巻（juans）を持たない書の巻の名


def vol_slug(book, did):
    return did[len(book) + 1:].rsplit('-', 1)[0]


def split_of(vid):
    """巻のページの ID（kangyosho-gengi など）なら (書, 巻の名)。そうでなければ None"""
    for b in SPLIT:
        if vid.startswith(b + '-') and '-' not in vid[len(b) + 1:]:
            return b, vid[len(b) + 1:]
    return None


def vol_ids(book, sut):
    out = []
    for did in sut['dan_ids']:
        v = book + '-' + vol_slug(book, did)
        if v not in out:
            out.append(v)
    return out


def vol_records(vid, records):
    """巻のページの sutra（写し）と段。records は書全体の (sutra, 段の並び) を返す関数"""
    book, slug = split_of(vid)
    sut, recs = records(book)
    jr = [r for r in recs if vol_slug(book, r['id']) == slug]
    assert jr, vid
    if 'juan' in jr[0] and sut.get('juans'):
        jk = str(jr[0]['juan'])
        jt = sut['juans'][jk].get('title') or ''
        jv = {jk: sut['juans'][jk]}
    else:
        jt = VOLNAME.get(slug, slug)
        jv = {'1': {'first': int(jr[0]['n']), 'title': jt}}
    v = dict(sut)
    v.update(id=vid, book=book, vol=jt, title=sut['title'] + '　' + jt,
             short=jt, page=vid + '.html',  # short はパンくずの最後（巻の名）に使う
             dan_ids=[r['id'] for r in jr], dan_count=len(jr), juans=jv)
    return v, jr
