from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import District, Division, Union, Upazila, UserLocation


class LevelListView(APIView):
    """প্রতিটি স্তরের তালিকা। ?q= দিয়ে সার্চ করা যায়।"""
    permission_classes = [IsAuthenticated]
    model = None
    parent_param = None   # যেমন "division"
    parent_field = None   # যেমন "division_id"
    fields = ("id", "name", "bn_name")

    def get(self, request):
        qs = self.model.objects.all()
        if self.parent_param:
            pid = request.query_params.get(self.parent_param, "")
            if not pid.isdigit():
                return Response({self.parent_param: [f"{self.parent_param} এর id দিন।"]}, status=400)
            qs = qs.filter(**{self.parent_field: int(pid)})
        q = (request.query_params.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(bn_name__icontains=q))
        return Response(list(qs.values(*self.fields)))


class DivisionListView(LevelListView):
    model = Division


class DistrictListView(LevelListView):
    model = District
    parent_param = "division"
    parent_field = "division_id"
    fields = ("id", "name", "bn_name", "latitude", "longitude")


class UpazilaListView(LevelListView):
    model = Upazila
    parent_param = "district"
    parent_field = "district_id"


class UnionListView(LevelListView):
    model = Union
    parent_param = "upazila"
    parent_field = "upazila_id"


def pick(o):
    return {"id": o.id, "name": o.name, "bn_name": o.bn_name} if o else None


def location_dict(loc):
    parts = [x.bn_name for x in (loc.union, loc.upazila, loc.district) if x]
    return {
        "is_set": True,
        "division": pick(loc.division),
        "district": pick(loc.district),
        "upazila": pick(loc.upazila),
        "union": pick(loc.union),
        "label": ", ".join(parts),   # যেমন: "রামগতি, লক্ষ্মীপুর"
    }


class MyLocationView(APIView):
    """GET: আমার সংরক্ষিত এলাকা। PUT: নতুন এলাকা সংরক্ষণ"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        loc = (UserLocation.objects
               .select_related("division", "district", "upazila", "union")
               .filter(user=request.user).first())
        if not loc:
            return Response({"is_set": False})
        return Response(location_dict(loc))

    def put(self, request):
        errors, objs = {}, {}
        for key, model, required in (
            ("division", Division, True),
            ("district", District, True),
            ("upazila", Upazila, True),
            ("union", Union, False),
        ):
            raw = str(request.data.get(key) or "").strip()
            if not raw:
                if required:
                    errors[key] = ["এটি বাধ্যতামূলক।"]
                objs[key] = None
                continue
            obj = model.objects.filter(pk=int(raw)).first() if raw.isdigit() else None
            if not obj:
                errors[key] = ["সঠিক id দিন।"]
            objs[key] = obj
        if errors:
            return Response(errors, status=400)

        div, dis, upa, uni = objs["division"], objs["district"], objs["upazila"], objs["union"]
        if dis.division_id != div.id:
            return Response({"district": ["এই জেলা ওই বিভাগের নয়।"]}, status=400)
        if upa.district_id != dis.id:
            return Response({"upazila": ["এই উপজেলা ওই জেলার নয়।"]}, status=400)
        if uni and uni.upazila_id != upa.id:
            return Response({"union": ["এই ইউনিয়ন ওই উপজেলার নয়।"]}, status=400)

        loc, _ = UserLocation.objects.update_or_create(
            user=request.user,
            defaults={"division": div, "district": dis, "upazila": upa, "union": uni},
        )

        data = location_dict(loc)
        profile = getattr(request.user, "profile", None)
        if profile:  # প্রোফাইল থাকলে "আমার এলাকা" লেখাও বদলে যাবে
            profile.area = data["label"][:150]
            profile.save(update_fields=["area", "updated_at"])
        return Response(data)