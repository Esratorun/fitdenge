"""M7 demo topluluk verisi – FR-17, FR-18, FR-19, AC-11.1, V-43, V-46, V-47.

``python -m seed --demo`` ile M6 odalarından sonra yüklenir (NFR-07 kullanılabilirlik testi ve
UAT için):

* Topluluk üyeleri (V-46): demo.kullanici1, demo.kullanici2, onaylı demo.diyetisyen1 ve demo.koc1;
  bekleyen / reddedilmiş uzmanlar ve admin gönderi paylaşmaz.
* 24 gönderi (sayfa başına 20 → "Daha fazla göster" denenebilir, V-43), son 3 güne yayılmış; en
  yenisi görselli (küçük PNG, ``upload_dir/posts``), biri günlük ilerleme kartıyla (V-47).
* Beğeniler, yorumlar ve takip ilişkileri: kullanici1 diyetisyen1 ve koc1'i, kullanici2
  kullanici1'i takip eder ("Takip Ettiklerim", AC-11.4).

Tekrar çalıştırıldığında çoğaltmaz: demo üyelerinin gönderisi varsa topluluk verisi atlanır. Tüm
metinler uydurmadır.
"""

import struct
import zlib
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.core.clock import local_date
from fitdenge.models import Comment, Follow, Like, Post, User
from fitdenge.services.community import image_store
from fitdenge.services.experts import DocumentUpload

K1, K2 = "demo.kullanici1@ornek.com", "demo.kullanici2@ornek.com"
D1, C1 = "demo.diyetisyen1@ornek.com", "demo.koc1@ornek.com"
MEMBERS = (K1, K2, D1, C1)

# (yazar, metin) – en eskiden en yeniye; zamanlar "şimdi"den geriye 3'er saat aralıkla.
POSTS = (
    (K1, "Bugün kahvaltıda yulaf ve meyve yedim, güne enerjik başladım."),
    (D1, "Hatırlatma: Gün içinde su içmeyi unutmayın; hedef en az 2 litre."),
    (K2, "İlk 5 km koşumu tamamladım!"),
    (C1, "Isınmadan antrenmana başlamayın; 10 dakika hafif tempo yeterli."),
    (K1, "Akşam yemeğinde sebze çorbası ve salata."),
    (K2, "Bugün dinlenme günü, 30 dakika yürüyüş yaptım."),
    (D1, "Ara öğün önerisi: bir avuç çiğ badem ve bir elma."),
    (C1, "Haftada en az iki gün kuvvet antrenmanı öneriyorum."),
    (K1, "Su hedefime bu hafta her gün ulaştım."),
    (K2, "Öğle yemeğinde mercimek çorbası, çok doyurucu."),
    (D1, "Paketli gıdalarda etiket okumayı alışkanlık haline getirin."),
    (C1, "Esneme hareketleri sakatlık riskini azaltır."),
    (K1, "Yeni tarif denedim: fırında sebzeli tavuk."),
    (K2, "Bisikletle işe gittim, harika bir gündü."),
    (D1, "Kahvaltıyı atlamamak gün içindeki atıştırmaları azaltır."),
    (C1, "Uyku da antrenmanın bir parçası; 7-8 saat hedefleyin."),
    (K1, "Bugün merdivenleri kullandım, asansöre binmedim."),
    (K2, "Yüzmeye başladım, ilk ders keyifliydi."),
    (D1, "Mevsim sebzeleri hem lezzetli hem besleyici."),
    (C1, "Koşu sonrası soğuma yürüyüşünü ihmal etmeyin."),
    (K1, "Günün özeti: hedefe çok yakınım."),  # günlük ilerleme kartı (V-47)
    (K2, "Öğün planımı hafta başında hazırladım."),
    (C1, "Bu haftanın hedefi: her gün 8000 adım."),
    (K1, "Bugünkü öğle yemeğim, ızgara tavuk ve bulgur."),  # görselli (en yeni)
)
CARD_INDEX = 20
IMAGE_INDEX = 23
STEP = timedelta(hours=3)
CARD_VALUES = (Decimal("1850.0"), 300, 2000)  # alınan kcal, yakılan kcal, su ml (V-47)

# (gönderi sırası, beğenen)
LIKES = ((23, K2), (23, D1), (23, C1), (22, K1), (21, K1), (20, D1), (20, K2), (18, K1), (2, K1))
# (gönderi sırası, yazar, metin)
COMMENTS = (
    (23, D1, "Dengeli bir tabak, eline sağlık!"),
    (23, K2, "Tarifini paylaşır mısın?"),
    (22, K1, "Hedefe birlikte yürüyelim."),
    (20, C1, "Harika ilerleme, devam!"),
    (2, D1, "Tebrikler, ilk 5 km önemli bir adım."),
)
FOLLOWS = ((K1, D1), (K1, C1), (K2, K1))


def demo_png(width: int = 48, height: int = 32) -> bytes:
    """Gönderi görseli: düz yeşil, geçerli küçük PNG (gerçek bir fotoğraf değildir)."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    row = b"\x00" + b"\x4c\xaf\x50" * width
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(row * height))
        + chunk(b"IEND", b"")
    )


def _members(session: Session) -> dict[str, User]:
    users = session.scalars(select(User).where(User.email.in_(MEMBERS)))
    return {user.email: user for user in users}


def seed_demo_community(session: Session, upload_dir: Path, now: datetime) -> dict[str, int]:
    """M7 demo verisini yükler; eklenen gönderi, beğeni, yorum ve takip sayılarını döndürür."""
    created = {"gönderi": 0, "beğeni": 0, "yorum": 0, "takip": 0}
    users = _members(session)
    ids = [user.id for user in users.values()]
    if session.scalar(select(Post.id).where(Post.author_id.in_(ids)).limit(1)) is not None:
        return created
    store = image_store(upload_dir)
    first = now - STEP * len(POSTS)
    posts = []
    for index, (email, body) in enumerate(POSTS):
        post = Post(author_id=users[email].id, body=body, created_at=first + STEP * (index + 1))
        if index == CARD_INDEX:
            post.progress_date = local_date(post.created_at)  # paylaşım günü (V-47)
            post.progress_kcal_in, post.progress_kcal_burned, post.progress_water_ml = CARD_VALUES
        if index == IMAGE_INDEX:
            image = DocumentUpload("ogle.png", "image/png", demo_png())
            post.image_path = store.save(users[email].id, image)
        posts.append(post)
    session.add_all(posts)
    session.flush()
    created["gönderi"] = len(posts)
    for index, email in LIKES:
        post = posts[index]
        session.add(Like(user_id=users[email].id, post_id=post.id, created_at=post.created_at))
    for index, email, body in COMMENTS:
        post = posts[index]
        session.add(
            Comment(
                post_id=post.id,
                author_id=users[email].id,
                body=body,
                created_at=min(post.created_at + timedelta(minutes=30), now),
            )
        )
    for follower, followee in FOLLOWS:
        session.add(
            Follow(follower_id=users[follower].id, followee_id=users[followee].id, created_at=first)
        )
    created.update({"beğeni": len(LIKES), "yorum": len(COMMENTS), "takip": len(FOLLOWS)})
    return created
