from flask_caching import Cache

cache = Cache()


def clear_admin_list_caches():
    from routes.admin import get_companies_cached, get_students_cached

    cache.delete_memoized(get_students_cached)
    cache.delete_memoized(get_companies_cached)