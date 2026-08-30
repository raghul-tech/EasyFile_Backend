from rest_framework.pagination import PageNumberPagination


class AppPagination(PageNumberPagination):
    """App pagination class"""

    page_size = 24
    page_size_query_param = "page_size"
    max_page_size = 100
