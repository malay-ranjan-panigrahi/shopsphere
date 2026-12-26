import { useEffect, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import {
  Package,
  CalendarDays,
  RefreshCw,
  ChevronDown,
  ChevronUp,
  XCircle,
  ShoppingBag,
  CheckCircle2,
  Clock3,
} from 'lucide-react'

import api from '../lib/api'

const formatPrice = (value) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  }).format(Number(value || 0))

const formatDate = (value) =>
  new Date(value).toLocaleString('en-IN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  })

function OrdersPage({ onToast, onNotificationsChanged }) {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [loadingMore, setLoadingMore] = useState(false)
  const [error, setError] = useState('')

  const [skip, setSkip] = useState(0)
  const [hasMore, setHasMore] = useState(false)

  const [expandedId, setExpandedId] = useState(null)
  const [orderDetails, setOrderDetails] = useState({})
  const [detailsLoading, setDetailsLoading] = useState(null)
  const [cancelLoading, setCancelLoading] = useState(null)
  const [reloadKey, setReloadKey] = useState(0)

  useEffect(() => {
    let active = true

    const loadOrders = async () => {
      setLoading(true)
      setError('')

      try {
        const response = await api.get('/orders', {
          params: { skip: 0, limit: 10 },
        })

        if (!active) return

        setOrders(response.data)
        setSkip(response.data.length)
        setHasMore(response.data.length === 10)
      } catch (err) {
        if (!active) return

        setError(
          err.response?.data?.detail ||
          'Unable to load your orders.'
        )
      } finally {
        if (active) setLoading(false)
      }
    }

    loadOrders()

    return () => {
      active = false
    }
  }, [reloadKey])

  const loadMore = async () => {
    setLoadingMore(true)

    try {
      const response = await api.get('/orders', {
        params: { skip, limit: 10 },
      })

      setOrders((previous) => [...previous, ...response.data])
      setSkip((previous) => previous + response.data.length)
      setHasMore(response.data.length === 10)
    } catch (err) {
      onToast(
        err.response?.data?.detail ||
        'Unable to load more orders.'
      )
    } finally {
      setLoadingMore(false)
    }
  }

  const toggleDetails = async (orderId) => {
    if (expandedId === orderId) {
      setExpandedId(null)
      return
    }

    setExpandedId(orderId)

    if (orderDetails[orderId]) return

    setDetailsLoading(orderId)

    try {
      const response = await api.get(`/orders/${orderId}`)

      setOrderDetails((previous) => ({
        ...previous,
        [orderId]: response.data,
      }))
    } catch (err) {
      onToast(
        err.response?.data?.detail ||
        'Unable to load order details.'
      )
      setExpandedId(null)
    } finally {
      setDetailsLoading(null)
    }
  }

  const cancelOrder = async (orderId) => {
    const confirmed = window.confirm(
      `Are you sure you want to cancel order #${orderId}?`
    )

    if (!confirmed) return

    setCancelLoading(orderId)

    try {
      const response = await api.post(
        `/orders/${orderId}/cancel`
      )

      setOrders((previous) =>
        previous.map((order) =>
          order.id === orderId ? response.data : order
        )
      )

      setOrderDetails((previous) => ({
        ...previous,
        [orderId]: response.data,
      }))

      onToast(`Order #${orderId} cancelled successfully.`)

      await onNotificationsChanged()
    } catch (err) {
      onToast(
        err.response?.data?.detail ||
        'Unable to cancel this order.'
      )
    } finally {
      setCancelLoading(null)
    }
  }

  const getStatusIcon = (status) => {
    if (status === 'CONFIRMED' || status === 'DELIVERED') {
      return CheckCircle2
    }

    if (status === 'CANCELLED') {
      return XCircle
    }

    return Clock3
  }

  return (
    <section className="account-page container">

      <div className="account-page-header">
        <div>
          <span className="section-eyebrow">YOUR ACCOUNT</span>
          <h1>My Orders<span>.</span></h1>
          <p>Track your purchases and manage your orders.</p>
        </div>

        <button
          className="secondary-button"
          onClick={() => {
            setOrders([])
            setOrderDetails({})
            setExpandedId(null)
            setSkip(0)
            setReloadKey((previous) => previous + 1)
          }}
        >
          <RefreshCw size={17} />
          Refresh
        </button>
      </div>

      {!loading && !error && (
        <div className="account-summary">
          <div className="summary-icon">
            <Package size={24} />
          </div>
          <div>
            <strong>{orders.length}{hasMore ? '+' : ''}</strong>
            <span>Orders loaded</span>
          </div>
        </div>
      )}

      {loading && (
        <div className="page-loading">
          <RefreshCw className="spin-icon" size={28} />
          <p>Loading your orders...</p>
        </div>
      )}

      {!loading && error && (
        <div className="page-empty">
          <Package size={45} />
          <h3>Unable to load orders</h3>
          <p>{error}</p>
          <button
            className="primary-button"
            onClick={() => setReloadKey((previous) => previous + 1)}
          >
            Try again
          </button>
        </div>
      )}

      {!loading && !error && orders.length === 0 && (
        <div className="page-empty">
          <ShoppingBag size={50} />
          <h3>No orders yet</h3>
          <p>Your purchases will appear here after checkout.</p>
        </div>
      )}

      {!loading && !error && orders.length > 0 && (
        <div className="orders-list">
          {orders.map((order, index) => {
            const StatusIcon = getStatusIcon(order.status)
            const details = orderDetails[order.id]
            const expanded = expandedId === order.id

            return (
              <motion.article
                className="order-card"
                key={order.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
              >
                <div className="order-card-main">

                  <div className="order-icon">
                    <ShoppingBag size={25} />
                  </div>

                  <div className="order-information">
                    <div className="order-title-row">
                      <strong>Order #{order.id}</strong>

                      <span className={`status-badge status-${order.status.toLowerCase()}`}>
                        <StatusIcon size={13} />
                        {order.status}
                      </span>
                    </div>

                    <div className="order-meta">
                      <span>
                        <CalendarDays size={14} />
                        {formatDate(order.created_at)}
                      </span>

                      <span>
                        <Package size={14} />
                        {order.items.length} product(s)
                      </span>
                    </div>

                    <strong className="order-amount">
                      {formatPrice(order.total_amount)}
                    </strong>
                  </div>

                  <div className="order-actions">

                    {order.status === 'PENDING' && (
                      <button
                        className="cancel-order-button"
                        disabled={cancelLoading === order.id}
                        onClick={() => cancelOrder(order.id)}
                      >
                        <XCircle size={15} />
                        {cancelLoading === order.id
                          ? 'Cancelling...'
                          : 'Cancel'}
                      </button>
                    )}

                    <button
                      className="details-button"
                      onClick={() => toggleDetails(order.id)}
                    >
                      Details
                      {expanded
                        ? <ChevronUp size={16} />
                        : <ChevronDown size={16} />}
                    </button>
                  </div>

                </div>

                <AnimatePresence>
                  {expanded && (
                    <motion.div
                      className="order-details"
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: 'auto', opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                    >
                      {detailsLoading === order.id ? (
                        <p>Loading order details...</p>
                      ) : details ? (
                        <>
                          <h4>Order items</h4>

                          {details.items.map((item) => (
                            <div
                              className="order-item"
                              key={item.id}
                            >
                              <div>
                                <strong>{item.product_name}</strong>
                                <span>
                                  {formatPrice(item.unit_price)} × {item.quantity}
                                </span>
                              </div>

                              <strong>
                                {formatPrice(item.subtotal)}
                              </strong>
                            </div>
                          ))}

                          <div className="order-total-row">
                            <span>Total amount</span>
                            <strong>
                              {formatPrice(details.total_amount)}
                            </strong>
                          </div>

                          <div className="order-reference">
                            Order status: <strong>{details.status}</strong>
                          </div>
                        </>
                      ) : null}
                    </motion.div>
                  )}
                </AnimatePresence>

              </motion.article>
            )
          })}
        </div>
      )}

      {hasMore && !loading && !error && (
        <div className="load-more-container">
          <button
            className="secondary-button"
            disabled={loadingMore}
            onClick={loadMore}
          >
            {loadingMore ? 'Loading...' : 'Load more orders'}
            <ChevronDown size={17} />
          </button>
        </div>
      )}

    </section>
  )
}

export default OrdersPage