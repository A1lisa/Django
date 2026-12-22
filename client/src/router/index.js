import {createRouter, createWebHistory} from 'vue-router'
import FlowerCategoryList from '../components/FlowerCategoryList.vue'
import ProductList from '../components/ProductList.vue'
import OrderList from '../components/OrderList.vue'
import OrderItemList from '../components/OrderItemList.vue'
import SubscriptionLogList from '../components/SubscriptionLogList.vue'
import LoginPage from '@/pages/LoginPage.vue'
import RegisterView from '@/pages/RegisterView.vue'
import useProfileStore from '@/stores/profileStore'
import TOTPPage from '@/pages/TOTPPage.vue'
import CartList from '../components/CartList.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: 'active',
  linkExactActiveClass: 'active-exact',
  routes: [
    { 
      path: '/register', name: 'register', component: RegisterView 
    },
    { 
      path: '/cart', component: CartList 
    },
    {
      path: "/",
      redirect: "/products"
    },
    {
      path: "/login",
      component: LoginPage
    },
    {
      path: "/categories",
      component: FlowerCategoryList
    },
    {
      path: "/products",
      component: ProductList
    },
    {
      path: "/orders",
      component: OrderList
    },
    {
      path: "/order-items",
      component: OrderItemList
    },
    {
      path: "/subscriptions",
      component: SubscriptionLogList
    },
    {
      path: "/totp",
      component: TOTPPage
    }

  ],
})


export default router