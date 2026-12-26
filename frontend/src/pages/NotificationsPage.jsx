import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import {
  Bell,
  Package,
  AlertCircle,
  CheckCircle2,
  RefreshCw,
  Check,
  ArrowRight,
  ShoppingBag,
} from 'lucide-react'

import api from '../lib/api'

const formatDate = (value) =>
  new Date(value).toLocaleString('en-IN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  })

function getNotificationIcon(type) {
  switch (type) {
    case 'ORDER_PLACED':
    case 'ORDER_CANCELLED':
      return Package
    case 'PAYMENT_SUCCESS':
      return CheckCircle2
    case 'PAYMENT_FAILED':
      return AlertCircle
    default:
      return Bell
  }
}

export default function NotificationsPage({
  onToast,
  onUnreadCountChange,
  onOpenOrders,
}) {
  const [notifications, setNotifications] = useState([])
  const [unreadCount, setUnreadCount] = useState(0)
  const [filter, setFilter] = useState('all')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [busyId, setBusyId] = useState(null)
  const [selectedId, setSelectedId] = useState(null)
  const [selectedDetails, setSelectedDetails] = useState(null)
  const [reloadKey, setReloadKey] = useState(0)

  useEffect(() => {
    let active = true

    const loadNotifications = async () => {
      setLoading(true)
      setError('')

      try {
        const [listResponse, countResponse] = await Promise.all([
          api.get('/notifications', {
            params: { skip: 0, limit: 100 },
          }),
          api.get('/notifications/unread-count'),
        ])

        if (!active) return

        setNotifications(listResponse.data)
        setUnreadCount(countResponse.data.unread_count)
        onUnreadCountChange(countResponse.data.unread_count)
      } catch (requestError) {
        if (!active) return

        setError(
          requestError.response?.data?.detail ||
          'Unable to load notifications.'
        )
      } finally {
        if (active) setLoading(false)
      }
    }

    loadNotifications()

    return () => {
      active = false
    }
  }, [reloadKey, onUnreadCountChange])

  const openNotification = async (notification) => {
    if (selectedId === notification.id) {
      setSelectedId(null)
      setSelectedDetails(null)
      return
    }

    setSelectedId(notification.id)
    setSelectedDetails(null)

    try {
      const response = await api.get(`/notifications/${notification.id}`)
      setSelectedDetails(response.data)
    } catch (requestError) {
      onToast(
        requestError.response?.data?.detail ||
        'Unable to open notification.'
      )
    }
  }

  const markAsRead = async (notification) => {
    if (notification.is_read) return

    setBusyId(notification.id)

    try {
      const response = await api.put(
        `/notifications/${notification.id}/read`
      )

      setNotifications((previous) =>
        previous.map((item) =>
          item.id === notification.id ? response.data : item
        )
      )

      const nextUnreadCount = Math.max(0, unreadCount - 1)
      setUnreadCount(nextUnreadCount)
      onUnreadCountChange(nextUnreadCount)

      if (selectedDetails?.id === notification.id) {
        setSelectedDetails(response.data)
      }

      onToast('Notification marked as read.')
    } catch (requestError) {
      onToast(
        requestError.response?.data?.detail ||
        'Unable to update notification.'
      )
    } finally {
      setBusyId(null)
    }
  }

  const visibleNotifications = notifications.filter((notification) => {
    if (filter === 'unread') return !notification.is_read
    if (filter === 'read') return notification.is_read
    return true
  })

  return (
    <section className="account-page container">
      <div className="account-page-header">
        <div>
          <span className="section-eyebrow">STAY UPDATED</span>
          <h1>Notifications<span>.</span></h1>
          <p>Important updates about your ShopSphere activity.</p>
        </div>

        <button
          type="button"
          className="secondary-button"
          onClick={() => {
            setSelectedId(null)
            setSelectedDetails(null)
            setReloadKey((previous) => previous + 1)
          }}
        >
          <RefreshCw size={17} />
          Refresh
        </button>
      </div>

      <div className="notification-summary">
        <div className="summary-icon">
          <Bell size={24} />
        </div>
        <div>
          <strong>{unreadCount}</strong>
          <span>Unread notifications</span>
        </div>
      </div>

      <div className="notification-toolbar">
        <div className="filter-list">
          <button
            type="button"
            className={filter === 'all' ? 'filter-chip active' : 'filter-chip'}
            onClick={() => setFilter('all')}
          >
            All ({notifications.length})
          </button>
          <button
            type="button"
            className={filter === 'unread' ? 'filter-chip active' : 'filter-chip'}
            onClick={() => setFilter('unread')}
          >
            Unread ({unreadCount})
          </button>
          <button
            type="button"
            className={filter === 'read' ? 'filter-chip active' : 'filter-chip'}
            onClick={() => setFilter('read')}
          >
            Read ({notifications.length - unreadCount})
          </button>
        </div>
      </div>

      {loading && (
        <div className="page-loading">
          <RefreshCw className="spin-icon" size={28} />
          <p>Loading notifications...</p>
        </div>
      )}

      {!loading && error && (
        <div className="page-empty">
          <Bell size={45} />
          <h3>Unable to load notifications</h3>
          <p>{error}</p>
          <button
            type="button"
            className="primary-button"
            onClick={() => setReloadKey((previous) => previous + 1)}
          >
            Try again
          </button>
        </div>
      )}

      {!loading && !error && visibleNotifications.length === 0 && (
        <div className="page-empty">
          <Bell size={48} />
          <h3>
            {filter === 'unread'
              ? 'You are all caught up!'
              : 'No notifications yet'}
          </h3>
          <p>
            {filter === 'unread'
              ? 'You have no unread notifications.'
              : 'Your updates will appear here.'}
          </p>
        </div>
      )}

      {!loading && !error && visibleNotifications.length > 0 && (
        <div className="notifications-list">
          {visibleNotifications.map((notification, index) => {
            const NotificationIcon = getNotificationIcon(
              notification.notification_type
            )
            const expanded = selectedId === notification.id

            return (
              <motion.article
                className={`notification-card ${!notification.is_read ? 'notification-unread' : ''}`}
                key={notification.id}
                initial={{ opacity: 0, y: 15 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.04 }}
              >
                <div className="notification-main">
                  <div className={`notification-icon ${notification.notification_type.toLowerCase()}`}>
                    <NotificationIcon size={22} />
                  </div>

                  <div className="notification-content">
                    <div className="notification-title-row">
                      <strong>{notification.title}</strong>
                      {!notification.is_read && <span className="unread-dot" />}
                    </div>
                    <p>{notification.message}</p>
                    <span className="notification-date">
                      {formatDate(notification.created_at)}
                    </span>
                  </div>

                  <div className="notification-actions">
                    <button
                      type="button"
                      className="details-button"
                      onClick={() => openNotification(notification)}
                    >
                      {expanded ? 'Close' : 'Details'}
                    </button>

                    {!notification.is_read && (
                      <button
                        type="button"
                        className="mark-read-button"
                        disabled={busyId === notification.id}
                        onClick={() => markAsRead(notification)}
                        title="Mark as read"
                        aria-label="Mark notification as read"
                      >
                        {busyId === notification.id
                          ? <RefreshCw size={16} />
                          : <Check size={16} />}
                      </button>
                    )}
                  </div>
                </div>

                {expanded && selectedDetails && (
                  <motion.div
                    className="notification-details"
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                  >
                    <p>{selectedDetails.message}</p>
                    {selectedDetails.order_id && (
                      <button
                        type="button"
                        className="secondary-button"
                        onClick={onOpenOrders}
                      >
                        <ShoppingBag size={15} />
                        View my orders
                        <ArrowRight size={15} />
                      </button>
                    )}
                  </motion.div>
                )}
              </motion.article>
            )
          })}
        </div>
      )}
    </section>
  )
}
