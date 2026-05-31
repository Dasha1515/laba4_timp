import logging

from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.post import Post
from app.models.service import Service
from app.models.status_history import StatusHistory
from app.models.user import User
from app.services.security import hash_password, verify_password

logger = logging.getLogger(__name__)

SERVICE_CATALOG = [
    {
        "code": "passport",
        "name": "Замена паспорта (плановая)",
        "price": "1 700 ₽",
        "term": "до 10 рабочих дней",
        "description": "Плановая замена паспорта по возрасту или при изменении данных.",
    },
    {
        "code": "passport-fast",
        "name": "Замена паспорта (срочная)",
        "price": "3 200 ₽",
        "term": "до 3 рабочих дней",
        "description": "Срочное оформление при утрате или выезде за границу.",
    },
    {
        "code": "registration",
        "name": "Регистрация по месту жительства",
        "price": "700 ₽",
        "term": "1 рабочий день",
        "description": "Постановка или снятие с регистрационного учёта.",
    },
    {
        "code": "certificate",
        "name": "Выдача адресной справки",
        "price": "350 ₽",
        "term": "в день обращения",
        "description": "Справка о регистрации в электронном виде.",
    },
    {
        "code": "appointment",
        "name": "Запись на приём",
        "price": "0 ₽",
        "term": "по расписанию",
        "description": "Запись в МФЦ или территориальный центр.",
    },
]


def seed_services(db: Session) -> None:
    if db.query(Service).count() > 0:
        return
    for item in SERVICE_CATALOG:
        db.add(Service(**item))
    db.commit()
    logger.info("Seeded %s services", len(SERVICE_CATALOG))


def _seed_documents_for_posts(db: Session, posts: list, demo: User, ivanov: User) -> None:
    if not posts:
        return
    docs = [
        Document(
            post_id=posts[0].id,
            uploaded_by_id=demo.id,
            doc_type="passport_scan",
            title="Паспорт: разворот с фото",
            file_name="passport_main.pdf",
            verification_status="verified",
            officer_note="Скан читаемый, данные совпадают.",
        ),
        Document(
            post_id=posts[0].id,
            uploaded_by_id=demo.id,
            doc_type="application_form",
            title="Заявление о замене паспорта",
            file_name="zayavlenie_passport.pdf",
            verification_status="verified",
        ),
        Document(
            post_id=posts[0].id,
            uploaded_by_id=demo.id,
            doc_type="photo",
            title="Фото 35×45 мм",
            file_name="photo.jpg",
            verification_status="pending",
        ),
        Document(
            post_id=posts[1].id,
            uploaded_by_id=posts[1].author_id,
            doc_type="registration_doc",
            title="Договор найма жилого помещения",
            file_name="dogovor_nayma.pdf",
            verification_status="pending",
        ),
        Document(
            post_id=posts[1].id,
            uploaded_by_id=posts[1].author_id,
            doc_type="passport_scan",
            title="Паспорт: страница с регистрацией",
            file_name="passport_reg.pdf",
            verification_status="pending",
        ),
        Document(
            post_id=posts[2].id,
            uploaded_by_id=posts[2].author_id,
            doc_type="application_form",
            title="Запрос адресной справки",
            file_name="spravka_request.pdf",
            verification_status="verified",
        ),
        Document(
            post_id=posts[2].id,
            uploaded_by_id=posts[2].author_id,
            doc_type="other",
            title="Согласие банка на запрос данных",
            file_name="bank_consent.pdf",
            verification_status="verified",
        ),
    ]
    if len(posts) > 3:
        docs.append(
            Document(
                post_id=posts[3].id,
                uploaded_by_id=posts[3].author_id,
                doc_type="application_form",
                title="Подтверждение записи в МФЦ",
                file_name="mfc_ticket.pdf",
                verification_status="pending",
            )
        )
    if len(posts) > 4:
        docs.append(
            Document(
                post_id=posts[4].id,
                uploaded_by_id=posts[4].author_id,
                doc_type="passport_scan",
                title="Справка об утрате (МВД)",
                file_name="utrata_spravka.pdf",
                verification_status="rejected",
                officer_note="Требуется оригинал справки, загрузите повторно.",
            )
        )
    db.add_all(docs)


def seed_users_and_posts(db: Session) -> None:
    if db.query(User).count() > 0:
        return

    services = {s.code: s for s in db.query(Service).all()}

    demo = User(email="demo@portal.ru", username="demo", hashed_password=hash_password("demo1234"))
    ivanov = User(email="ivanov@example.ru", username="ivanov", hashed_password=hash_password("demo1234"))
    petrova = User(email="petrova@example.ru", username="petrova", hashed_password=hash_password("demo1234"))
    db.add_all([demo, ivanov, petrova])
    db.flush()

    def svc(code):
        s = services.get(code) or services.get("passport")
        return s.code, s.id

    st_pass, id_pass = svc("passport")
    st_reg, id_reg = svc("registration")
    st_cert, id_cert = svc("certificate")
    st_appt, id_appt = svc("appointment")

    posts = [
        Post(
            title="Замена паспорта по возрасту",
            content="Прошу принять заявление на плановую замену паспорта.",
            author_id=demo.id,
            service_type=st_pass,
            service_id=id_pass,
            status="in_progress",
        ),
        Post(
            title="Регистрация по новому адресу",
            content="Постоянная регистрация: г. Новосибирск, ул. Примерная, д. 10.",
            author_id=ivanov.id,
            service_type=st_reg,
            service_id=id_reg,
            status="new",
        ),
        Post(
            title="Адресная справка для банка",
            content="Справка для ипотечного отдела в электронном виде.",
            author_id=demo.id,
            service_type=st_cert,
            service_id=id_cert,
            status="done",
        ),
        Post(
            title="Запись в МФЦ на подачу документов",
            content="Прошу записать на 15.06, утренний интервал.",
            author_id=petrova.id,
            service_type=st_appt,
            service_id=id_appt,
            status="new",
        ),
        Post(
            title="Срочная замена паспорта",
            content="Утрата паспорта, необходимо срочное оформление.",
            author_id=petrova.id,
            service_type="passport-fast",
            service_id=services["passport-fast"].id,
            status="in_progress",
        ),
    ]
    db.add_all(posts)
    db.flush()

    for post in posts:
        db.add(
            StatusHistory(
                post_id=post.id,
                old_status="new",
                new_status=post.status,
                changed_by_id=post.author_id,
            )
        )

    _seed_documents_for_posts(db, posts, demo, ivanov)
    db.commit()
    logger.info("Seeded 3 users, 5 posts, documents, status history")


def seed_documents_if_empty(db: Session) -> None:
    if db.query(Document).count() > 0:
        return
    posts = db.query(Post).order_by(Post.id).all()
    if not posts:
        return
    users = {u.username: u for u in db.query(User).all()}
    demo = users.get("demo") or users[list(users.keys())[0]]
    ivanov = users.get("ivanov") or demo
    _seed_documents_for_posts(db, posts, demo, ivanov)
    db.commit()
    logger.info("Seeded documents for existing posts")


def backfill_existing(db: Session) -> None:
    services = {s.code: s.id for s in db.query(Service).all()}
    for post in db.query(Post).all():
        if post.service_id is None and post.service_type in services:
            post.service_id = services[post.service_type]
        if post.service_type == "passport-fast" and "passport-fast" in services:
            post.service_id = services["passport-fast"]
        if db.query(StatusHistory).filter(StatusHistory.post_id == post.id).count() == 0:
            db.add(
                StatusHistory(
                    post_id=post.id,
                    old_status="new",
                    new_status=post.status,
                    changed_by_id=post.author_id,
                )
            )
    db.commit()


PAGINATION_DEMO_POSTS = [
    ("Выписка из реестра — электронная", "certificate", "new"),
    ("Продление загранпаспорта", "passport", "in_progress"),
    ("Смена фамилии в паспорте", "passport", "new"),
    ("Регистрация ребёнка по месту жительства", "registration", "in_progress"),
    ("Справка об отсутствии судимости", "certificate", "done"),
    ("Запись в МФЦ — вечерний слот", "appointment", "new"),
    ("Утеря паспорта — восстановление", "passport-fast", "in_progress"),
    ("Справка для военкомата", "certificate", "done"),
    ("Временная регистрация на 3 месяца", "registration", "new"),
    ("Замена паспорта — смена фото", "passport", "in_progress"),
    ("Справка о составе семьи", "certificate", "new"),
    ("Запись на приём — суббота", "appointment", "done"),
    ("Срочная справка для визы", "passport-fast", "in_progress"),
    ("Снятие с регистрационного учёта", "registration", "done"),
    ("Дубликат паспорта взамен испорченного", "passport", "new"),
    ("Справка для опеки", "certificate", "in_progress"),
    ("Перенос записи в МФЦ", "appointment", "new"),
    ("Регистрация по месту пребывания", "registration", "in_progress"),
    ("Справка о трудовой деятельности", "certificate", "done"),
    ("Заявление на Госуслуги — сопровождение", "appointment", "done"),
]


def seed_pagination_posts(db: Session, min_posts: int = 22) -> None:
    services = {s.code: s for s in db.query(Service).all()}
    if not services:
        return

    demo = db.query(User).filter(User.username == "demo").first()
    if not demo:
        return

    existing_titles = {p.title for p in db.query(Post).filter(Post.author_id == demo.id).all()}
    current = len(existing_titles)
    if current >= min_posts:
        return

    added = []
    for title, service_code, status in PAGINATION_DEMO_POSTS:
        if title in existing_titles:
            continue
        if current + len(added) >= min_posts:
            break
        svc = services.get(service_code) or services.get("passport")
        post = Post(
            title=title,
            content=f"Тестовое обращение для демонстрации реестра и пагинации. Услуга: {svc.name}.",
            author_id=demo.id,
            service_type=svc.code,
            service_id=svc.id,
            status=status,
        )
        added.append(post)
        existing_titles.add(title)

    if not added:
        return

    db.add_all(added)
    db.flush()
    for post in added:
        db.add(
            StatusHistory(
                post_id=post.id,
                old_status="new",
                new_status=post.status,
                changed_by_id=demo.id,
            )
        )
    db.commit()
    logger.info("Added %s pagination demo posts for user demo (total target >= %s)", len(added), min_posts)


def seed_extra_if_needed(db: Session) -> None:
    if db.query(Post).count() >= 5:
        return
    if db.query(User).count() == 0:
        return
    seed_services(db)
    services = {s.code: s for s in db.query(Service).all()}
    users = db.query(User).all()
    by_name = {u.username: u for u in users}
    demo = by_name.get("demo") or users[0]
    petrova = by_name.get("petrova")
    if not petrova:
        petrova = User(
            email="petrova@example.ru",
            username="petrova",
            hashed_password=hash_password("demo1234"),
        )
        db.add(petrova)
        db.flush()

    extra = []
    if db.query(Post).filter(Post.title.like("%МФЦ%")).count() == 0:
        s = services.get("appointment")
        extra.append(
            Post(
                title="Запись в МФЦ на подачу документов",
                content="Прошу записать на утренний интервал.",
                author_id=petrova.id,
                service_type="appointment",
                service_id=s.id if s else None,
                status="new",
            )
        )
    if db.query(Post).filter(Post.title.like("%Срочная%")).count() == 0:
        s = services.get("passport-fast")
        extra.append(
            Post(
                title="Срочная замена паспорта",
                content="Утрата паспорта, срочное оформление.",
                author_id=petrova.id,
                service_type="passport-fast",
                service_id=s.id if s else None,
                status="in_progress",
            )
        )
    if extra:
        db.add_all(extra)
        db.flush()
        for post in extra:
            db.add(
                StatusHistory(
                    post_id=post.id,
                    old_status="new",
                    new_status=post.status,
                    changed_by_id=post.author_id,
                )
            )
        db.commit()
        logger.info("Added %s extra demo posts", len(extra))


def ensure_demo_user(db: Session) -> None:
    demo = db.query(User).filter(User.username == "demo").first()
    if demo is None:
        demo = User(
            email="demo@portal.ru",
            username="demo",
            hashed_password=hash_password("demo1234"),
        )
        db.add(demo)
        db.commit()
        logger.info("Created user demo / demo1234")
        return
    if not verify_password("demo1234", demo.hashed_password):
        demo.hashed_password = hash_password("demo1234")
        db.commit()
        logger.info("Reset password for user demo -> demo1234")


def seed_demo_data(db: Session) -> None:
    seed_services(db)
    seed_users_and_posts(db)
    seed_extra_if_needed(db)
    ensure_demo_user(db)
    seed_pagination_posts(db)
    backfill_existing(db)
    seed_documents_if_empty(db)
