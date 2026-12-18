from django.db import transaction

from bangladesh_geo_data import get_districts, get_divisions, get_unions, get_upazilas
from locations.models import District, Division, Union, Upazila


def to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


with transaction.atomic():
    for d in get_divisions():
        div, _ = Division.objects.update_or_create(
            code=int(d["id"]),
            defaults={"name": d["name"], "bn_name": d["bn_name"]},
        )
        for di in get_districts(division_id=d["id"]):
            dis, _ = District.objects.update_or_create(
                code=int(di["id"]),
                defaults={
                    "division": div, "name": di["name"], "bn_name": di["bn_name"],
                    "latitude": to_float(di.get("lat")), "longitude": to_float(di.get("lon")),
                },
            )
            for up in get_upazilas(district_id=di["id"]):
                upa, _ = Upazila.objects.update_or_create(
                    code=int(up["id"]),
                    defaults={"district": dis, "name": up["name"], "bn_name": up["bn_name"]},
                )
                for un in get_unions(upazila_id=up["id"]):
                    Union.objects.update_or_create(
                        code=int(un["id"]),
                        defaults={"upazila": upa, "name": un["name"], "bn_name": un["bn_name"]},
                    )

print({
    "divisions": Division.objects.count(),
    "districts": District.objects.count(),
    "upazilas": Upazila.objects.count(),
    "unions": Union.objects.count(),
})