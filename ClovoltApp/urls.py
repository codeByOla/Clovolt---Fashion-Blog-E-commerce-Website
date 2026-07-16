from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("shop/", views.shop, name="shop"),
    path("blog/", views.blog, name="blog"),
    path("contact/", views.contact, name="contact"),
    path("signup/", views.signup, name="signup"),
    path("signin/", views.signin, name="signin"),
    path("logout/", views.signout, name="logout"),
    path("placeOrder/", views.placeOrder, name="placeOrder"),
    path("product/<int:product_id>/", views.product, name="product"),
    path("search/", views.search, name="search"),
    path("profile/", views.profile, name="profile"),
    path("cart/", views.cart_view, name="cart"),
    path("add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("remove/<int:product_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("update/<int:product_id>/", views.update_cart, name="update_cart"),
    path("checkout/<int:order_id>/", views.stripe_checkout, name="stripe_checkout"),
    path("success/<int:order_id>/", views.payment_success, name="payment_success"),
    path("apply-promo/", views.apply_promo, name="apply_promo"),
    path("privacy-policy/", views.privacy_policy, name="privacy_policy"),
    path("faq/", views.faq_view, name="faq"),
    path('blog/<int:blog_id>/', views.individual_blog, name='individual_blog'),

]
