"""버전별로 경로가 바뀌는 Wagtail import를 모으는 유일한 곳 (docs/TEST_STANDARDS.md §1.2).

테스트 파일은 wagtail을 직접 import하지 않고 여기서 가져온다. 업그레이드할 때는 이 파일만 고친다.
"""
try:  # Wagtail >= 3.0
    from wagtail.models import Collection, Page, Site
except ImportError:  # Wagtail 2.x
    from wagtail.core.models import Collection, Page, Site

try:  # Wagtail >= 5.0
    from wagtail.contrib.search_promotions.models import Query
except ImportError:  # Wagtail < 5.0
    from wagtail.search.models import Query

from wagtail.images.models import Image
from wagtail.search.backends import get_search_backend

__all__ = ["Collection", "Image", "Page", "Query", "Site", "get_search_backend"]
