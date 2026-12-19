from sqlalchemy.orm import Session
from sqlalchemy import select

import models


# получение или создание тегов бд
def get_or_create_tags(db: Session, tags_str: str) -> list[models.Tag]:
    tag_names = list({t.strip() for t in tags_str.split(",") if t.strip()})
    if not tag_names:
        return []

    existing_tags = db.scalars(
        select(models.Tag).where(models.Tag.name.in_(tag_names))
    ).all()
    existing_map = {tag.name: tag for tag in existing_tags}

    result_tags = []
    for name in tag_names:
        if name in existing_map:
            result_tags.append(existing_map[name])
        else:
            new_tag = models.Tag(name=name)
            db.add(new_tag)
            result_tags.append(new_tag)
    return result_tags
