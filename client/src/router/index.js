import {createRouter, createWebHistory} from 'vue-router'
import FlowerCategoryList from '../components/FlowerCategoryList.vue'
import ProductList from '../components/ProductList.vue'
//import CustomerList from '../components/CustomerList.vue'
import OrderList from '../components/OrderList.vue'
import OrderItemList from '../components/OrderItemList.vue'
import SubscriptionLogList from '../components/SubscriptionLogList.vue'

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        { path: '/', redirect: '/products' },
        { path: '/categories', component: FlowerCategoryList },
        { path: '/products', component: ProductList },
        //{ path: '/customers', component: CustomerList },
        { path: '/orders', component: OrderList },
        { path: '/order-items', component: OrderItemList },
        { path: '/subscriptions', component: SubscriptionLogList }
    ]
})

export default router