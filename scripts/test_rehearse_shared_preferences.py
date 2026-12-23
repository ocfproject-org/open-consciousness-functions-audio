import unittest

from rehearse_shared_preferences import ASSETS, PARENT, validate_plan


def fixture():
    routes = {}
    for locale, count in (("es", 89), ("pt-br", 90)):
        for i in range(count):
            routes[f"{locale}/page-{i}/index.html"] = [{
                "before": 'src="/assets/js/preferences-backup.js?v=old"',
                "after": f'src="/ocf-website-staging/{locale}/practice-assets/js/preferences-backup-{locale}.js?v=locale-backup-2"',
                "count": 1,
            }]
    return {"schema": 1, "base": PARENT, "assets": {name: [] for name in ASSETS}, "routes": routes}


class SharedPreferences(unittest.TestCase):
    def test_exact_locale_routes_approved(self):
        assets, routes = validate_plan(fixture())
        self.assertEqual(len(assets), 8)
        self.assertEqual(len(routes), 179)

    def test_wrong_locale_and_duplicate_route_binding_rejected(self):
        plan = fixture()
        route = plan["routes"]["es/page-0/index.html"]
        route[0]["after"] = route[0]["after"].replace("/es/", "/pt-br/")
        with self.assertRaisesRegex(ValueError, "missing its exact binding"):
            validate_plan(plan)
        plan = fixture()
        route = plan["routes"]["es/page-0/index.html"]
        route.append(dict(route[0]))
        with self.assertRaisesRegex(ValueError, "missing its exact binding"):
            validate_plan(plan)

    def test_no_english_or_extra_routes_or_markup_changes(self):
        plan = fixture()
        plan["routes"]["functions/index.html"] = []
        with self.assertRaisesRegex(ValueError, "route inventory"):
            validate_plan(plan)
        plan = fixture()
        plan["routes"]["es/page-0/index.html"].append({
            "before": "English content", "after": "Other content", "count": 1})
        with self.assertRaisesRegex(ValueError, "route slot"):
            validate_plan(plan)
