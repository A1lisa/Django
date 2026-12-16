import {createRouter, createWebHistory} from 'vue-router'
import FlowerCategoryList from '../components/FlowerCategoryList.vue'
import ProductList from '../components/ProductList.vue'
import OrderList from '../components/OrderList.vue'
import OrderItemList from '../components/OrderItemList.vue'
import SubscriptionLogList from '../components/SubscriptionLogList.vue'
import LoginPage from '@/pages/LoginPage.vue'
import useProfileStore from '@/stores/profileStore'
import TOTPPage from '@/pages/TOTPPage.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: 'active',
  linkExactActiveClass: 'active-exact',
  routes: [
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
/*const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        { path: '/', redirect: '/products' },
        { path: '/login', name: 'LoginPage', component: LoginPage },
        { path: '/categories', component: FlowerCategoryList },
        { path: '/products', component: ProductList },
        //{ path: '/customers', component: CustomerList },
        { path: '/orders', component: OrderList },
        { path: '/order-items', component: OrderItemList },
        { path: '/subscriptions', component: SubscriptionLogList }
    ]
})

router.beforeEach(async (to, from) => {
  const profileStore = useProfileStore();
  if (
    !profileStore.isAuthenticated &&
    to.name !== 'LoginPage'
    && to.name !== 'MainPage'
  ) {
    return { name: 'LoginPage' }
  }
})

export default router*/
