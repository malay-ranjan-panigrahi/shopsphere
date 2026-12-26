import { useCallback, useEffect, useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'

import {
  ArrowRight,
  Bell,
  Camera,
  CheckCircle2,
  Gamepad2,
  Heart,
  Headphones,
  Laptop,
  LogOut,
  Minus,
  Package,
  Plus,
  Search,
  ShoppingBag,
  Smartphone,
  Sparkles,
  Trash2,
  Truck,
  User,
  Watch,
  X,
  ShieldCheck,
  CreditCard,
} from 'lucide-react'

import api from './lib/api'
import './App.css'

import OrdersPage from './pages/OrdersPage'
import NotificationsPage from './pages/NotificationsPage'
import ProductDetailsPage from './pages/ProductDetailsPage'
import './pages/AccountPages.css'

const EMPTY_CART = {
  items: [],
  total_items: 0,
}

const formatPrice = (value) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  }).format(Number(value || 0))

function getProductIcon(name = '') {
  const value = name.toLowerCase()

  if (value.includes('headphone') || value.includes('audio')) return Headphones
  if (value.includes('phone') || value.includes('mobile')) return Smartphone
  if (value.includes('watch')) return Watch
  if (value.includes('camera')) return Camera
  if (value.includes('game')) return Gamepad2
  if (value.includes('laptop') || value.includes('computer')) return Laptop

  return Package
}

function App() {
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [user, setUser] = useState(null)
  const [cart, setCart] = useState(EMPTY_CART)

  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('all')
  const [sort, setSort] = useState('newest')

  const [wishlist, setWishlist] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('shopsphere_wishlist') || '[]')
    } catch {
      return []
    }
  })

  const [cartOpen, setCartOpen] = useState(false)
  const [authOpen, setAuthOpen] = useState(false)
  const [authMode, setAuthMode] = useState('login')
  const [accountOpen, setAccountOpen] = useState(false)

  const [authLoading, setAuthLoading] = useState(false)
  const [authError, setAuthError] = useState('')

  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  const [addingId, setAddingId] = useState(null)
  const [toast, setToast] = useState('')

  const [checkoutOrder, setCheckoutOrder] = useState(null)
  const [paymentMethod, setPaymentMethod] = useState('UPI')
  const [paymentLoading, setPaymentLoading] = useState(false)
  const [paymentStatus, setPaymentStatus] = useState('')

  const [activePage, setActivePage] = useState('home')
  const [selectedProduct, setSelectedProduct] = useState(null)
  const [pendingPage, setPendingPage] = useState(null)
  const [unreadCount, setUnreadCount] = useState(0)

  const refreshUnreadCount = useCallback(async () => {
    if (!localStorage.getItem('shopsphere_token')) {
      setUnreadCount(0)
      return
    }

    try {
      const response = await api.get('/notifications/unread-count')
      setUnreadCount(response.data.unread_count)
    } catch {
      setUnreadCount(0)
    }
  }, [])

  // Load products and existing user session
  useEffect(() => {
    let active = true

    const loadProducts = async () => {
      try {
        setLoading(true)

        const response = await api.get('/products/', {
          params: {
            skip: 0,
            limit: 100,
          },
        })

        if (active) {
          setProducts(
            response.data.filter((product) => product.is_active)
          )
          setError('')
        }
      } catch {
        if (active) {
          setError('Unable to load products. Please try again.')
        }
      } finally {
        if (active) setLoading(false)
      }
    }

    loadProducts()

    if (localStorage.getItem('shopsphere_token')) {
      api.get('/auth/me')
        .then(async (response) => {
          if (!active) return

          setUser(response.data)

          // Load the unread badge after the existing session is restored.
          try {
            const countResponse = await api.get('/notifications/unread-count')
            if (active) setUnreadCount(countResponse.data.unread_count)
          } catch {
            if (active) setUnreadCount(0)
          }
        })
        .catch(() => {
          localStorage.removeItem('shopsphere_token')
          if (active) setUser(null)
        })

      api.get('/cart')
        .then((response) => {
          if (active) setCart(response.data)
        })
        .catch(() => {
          if (active) setCart(EMPTY_CART)
        })
    }

    return () => {
      active = false
    }
  }, [])

  // Persist wishlist
  useEffect(() => {
    localStorage.setItem(
      'shopsphere_wishlist',
      JSON.stringify(wishlist)
    )
  }, [wishlist])

  // Toast notification
  useEffect(() => {
    if (!toast) return

    const timer = setTimeout(() => setToast(''), 3000)

    return () => clearTimeout(timer)
  }, [toast])

  const refreshCart = async () => {
    const response = await api.get('/cart')
    setCart(response.data)
  }

  // Product search, filters and sorting
  const visibleProducts = useMemo(() => {
    let result = [...products]

    if (search.trim()) {
      const query = search.toLowerCase()

      result = result.filter((product) =>
        `${product.name} ${product.description || ''}`
          .toLowerCase()
          .includes(query)
      )
    }

    if (filter === 'stock') {
      result = result.filter((product) => product.stock > 0)
    }

    if (filter === 'budget') {
      result = result.filter((product) => Number(product.price) < 1000)
    }

    if (filter === 'wishlist') {
      result = result.filter((product) => wishlist.includes(product.id))
    }

    if (sort === 'low') {
      result.sort((a, b) => Number(a.price) - Number(b.price))
    }

    if (sort === 'high') {
      result.sort((a, b) => Number(b.price) - Number(a.price))
    }

    if (sort === 'newest') {
      result.sort(
        (a, b) => new Date(b.created_at) - new Date(a.created_at)
      )
    }

    return result
  }, [products, search, filter, sort, wishlist])

  const cartCount = cart.items.reduce(
    (total, item) => total + Number(item.quantity),
    0
  )

  const cartTotal = cart.items.reduce(
    (total, item) =>
      total + Number(
        item.subtotal ??
        Number(item.price) * Number(item.quantity)
      ),
    0
  )

  const showMessage = (message) => setToast(message)

  // Convert FastAPI / network errors into useful form messages.
  const getAuthErrorMessage = (error) => {
    const detail = error.response?.data?.detail

    if (Array.isArray(detail)) {
      return detail
        .map((item) => {
          const location = Array.isArray(item.loc)
            ? item.loc.filter((part) => part !== 'body').join('.')
            : 'Input'
          return `${location}: ${item.msg || 'Invalid value'}`
        })
        .join(' | ')
    }

    if (typeof detail === 'string' && detail.trim()) {
      return detail
    }

    if (error.response) {
      const status = error.response.status

      if (status === 409) {
        return 'This email may already be registered. Please sign in instead.'
      }
      if (status === 401) {
        return 'Invalid email or password. Please check your credentials.'
      }
      if (status === 422) {
        return 'Some information is invalid. Please check the form fields.'
      }

      return `The server returned an error (${status}). Please try again.`
    }

    if (error.request) {
      return 'Cannot reach the ShopSphere backend. Check that the API server is running on port 8000.'
    }

    return error.message || 'Something went wrong. Please try again.'
  }

  // Login / Registration
  const handleAuth = async (event) => {
    event.preventDefault()

    setAuthLoading(true)
    setAuthError('')

    const normalizedEmail = email.trim().toLowerCase()
    let accountCreated = false

    try {
      // Register first when the user is on the registration form.
      if (authMode === 'register') {
        await api.post('/auth/register', {
          full_name: fullName.trim(),
          email: normalizedEmail,
          password,
        })
        accountCreated = true
      }

      // The backend returns an access_token from this endpoint.
      const loginResponse = await api.post('/auth/login', {
        email: normalizedEmail,
        password,
      })

      const token = loginResponse.data?.access_token
      if (!token) {
        throw new Error('The login response did not contain an access token.')
      }

      localStorage.setItem('shopsphere_token', token)

      // Profile is required to establish the signed-in session.
      let profileResponse
      try {
        profileResponse = await api.get('/auth/me')
      } catch (profileError) {
        localStorage.removeItem('shopsphere_token')
        throw profileError
      }

      setUser(profileResponse.data)

      // A cart-loading problem should not turn a successful login into a failure.
      try {
        const cartResponse = await api.get('/cart')
        setCart(cartResponse.data)
      } catch {
        setCart(EMPTY_CART)
        showMessage('Signed in successfully. Your cart could not be loaded right now.')
      }

      if (pendingPage) {
        setActivePage(pendingPage)
        setPendingPage(null)
      }

      setAuthOpen(false)
      setPassword('')
      setFullName('')
      setEmail(normalizedEmail)

      await refreshUnreadCount()
      showMessage('Welcome to ShopSphere!')
    } catch (error) {
      const message = getAuthErrorMessage(error)

      if (accountCreated) {
        // Registration succeeded, but the automatic login did not.
        // Keep the email/password so the user can retry from the Login form.
        setAuthMode('login')
        setAuthError(
          `Your account was created, but automatic sign-in failed. Please sign in with your new account. ${message}`
        )
      } else {
        setAuthError(message)
      }
    } finally {
      setAuthLoading(false)
    }
  }

  const logout = () => {
    localStorage.removeItem('shopsphere_token')

    setUser(null)
    setCart(EMPTY_CART)
    setUnreadCount(0)
    setAccountOpen(false)
    setActivePage('home')
    setSelectedProduct(null)
    setPendingPage(null)

    showMessage('You have been logged out.')
  }

  // Wishlist
  const toggleWishlist = (productId) => {
    setWishlist((previous) =>
      previous.includes(productId)
        ? previous.filter((id) => id !== productId)
        : [...previous, productId]
    )

    showMessage(
      wishlist.includes(productId)
        ? 'Removed from wishlist'
        : 'Added to wishlist'
    )
  }

  // Add product to cart
  const addToCart = async (product, quantity = 1) => {
    if (!user) {
      setAuthMode('login')
      setAuthOpen(true)
      showMessage('Please login to add products to your cart.')
      return
    }

    try {
      setAddingId(product.id)

      const response = await api.post('/cart/items', {
        product_id: product.id,
        quantity,
      })

      setCart(response.data)

      showMessage(`${product.name} (${quantity}) added to cart!`)
    } catch (error) {
      showMessage(
        error.response?.data?.detail || 'Unable to add product.'
      )
    } finally {
      setAddingId(null)
    }
  }

  // Update cart quantity
  const updateQuantity = async (productId, quantity) => {
    try {
      let response

      if (quantity <= 0) {
        response = await api.delete(
          `/cart/items/${productId}`
        )
      } else {
        response = await api.put(
          `/cart/items/${productId}`,
          { quantity }
        )
      }

      setCart(response.data)
    } catch (error) {
      showMessage(
        error.response?.data?.detail || 'Unable to update cart.'
      )
    }
  }

  // Checkout: create order
  const startCheckout = async () => {
    if (!user) {
      setCartOpen(false)
      setAuthOpen(true)
      return
    }

    try {
      const response = await api.post('/orders')

      setCheckoutOrder(response.data)
      setPaymentStatus('')
      setCart(EMPTY_CART)
      setCartOpen(false)
      await refreshUnreadCount()
    } catch (error) {
      showMessage(
        error.response?.data?.detail || 'Unable to create order.'
      )
    }
  }

  // Payment API
  const makePayment = async () => {
    if (!checkoutOrder) return

    setPaymentLoading(true)

    try {
      const response = await api.post('/payments', {
        order_id: checkoutOrder.id,
        payment_method: paymentMethod,
      })

      await refreshUnreadCount()

      if (response.data.status === 'SUCCESS') {
        setPaymentStatus('success')
        showMessage('Payment successful!')
      } else {
        setPaymentStatus('failed')
        showMessage('Payment failed. You can retry.')
      }
    } catch (error) {
      setPaymentStatus('failed')

      showMessage(
        error.response?.data?.detail || 'Payment could not be processed.'
      )
    } finally {
      setPaymentLoading(false)
    }
  }

  const closePayment = () => {
    setCheckoutOrder(null)
    setPaymentStatus('')
  }

  const goHome = () => {
    setSelectedProduct(null)
    setActivePage('home')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const openProducts = () => {
    setSelectedProduct(null)
    setActivePage('home')

    window.setTimeout(() => {
      document.getElementById('shop')?.scrollIntoView({
        behavior: 'smooth',
      })
    }, 50)
  }

  const openProductDetails = (product) => {
    setSelectedProduct(product)
    setActivePage('product')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const openProtectedPage = (page) => {
    setAccountOpen(false)

    if (!user) {
      setPendingPage(page)
      setAuthMode('login')
      setAuthError('')
      setAuthOpen(true)
      showMessage('Please login to continue.')
      return
    }

    setActivePage(page)
  }

  const closeAuth = () => {
    setAuthOpen(false)
    setPendingPage(null)
  }

  return (
    <div className="app-shell">

      {/* Announcement */}
      <div className="announcement">
        <Sparkles size={14} />
        <span>Discover something better. Welcome to ShopSphere.</span>
      </div>

      {/* Navbar */}
      <header className="site-header">
        <div className="container nav-inner">

          <button
            type="button"
            className="brand brand-button"
            onClick={goHome}
            style={{ border: 0, padding: 0, background: 'transparent', color: 'inherit', cursor: 'pointer' }}
            aria-label="ShopSphere home"
          >
            <span className="brand-symbol">
              <ShoppingBag size={22} />
            </span>
            <span>shop<span className="brand-highlight">sphere</span></span>
          </button>

          <nav className="nav-links" aria-label="Main navigation">
            <button
              type="button"
              className={activePage === 'home' ? 'active' : ''}
              onClick={goHome}
            >
              Home
            </button>

            <button type="button" onClick={openProducts}>
              Shop
            </button>

            <button
              type="button"
              className={activePage === 'orders' ? 'active' : ''}
              onClick={() => openProtectedPage('orders')}
            >
              My Orders
            </button>

            <button
              type="button"
              className={activePage === 'notifications' ? 'active' : ''}
              onClick={() => openProtectedPage('notifications')}
            >
              <Bell size={15} />
              Notifications
              {unreadCount > 0 && (
                <span className="nav-notification-count">
                  {unreadCount > 99 ? '99+' : unreadCount}
                </span>
              )}
            </button>

            <button
              type="button"
              onClick={() => {
                setActivePage('home')
                window.setTimeout(() => {
                  document.getElementById('features')?.scrollIntoView({
                    behavior: 'smooth',
                  })
                }, 50)
              }}
            >
              Why ShopSphere
            </button>
          </nav>

          <div className="nav-actions">

            <label className="search-box">
              <Search size={18} />
              <input
                type="search"
                placeholder="Search products..."
                value={search}
                onChange={(event) => {
                  setSearch(event.target.value)
                  if (activePage !== 'home') {
                    setActivePage('home')
                  }
                  window.setTimeout(() => {
                    document.getElementById('shop')?.scrollIntoView({
                      behavior: 'smooth',
                    })
                  }, 50)
                }}
              />
            </label>

            <button
              className="icon-button"
              aria-label="Wishlist"
              onClick={() => {
                setFilter(filter === 'wishlist' ? 'all' : 'wishlist')
                openProducts()
              }}
            >
              <Heart size={20} />
              {wishlist.length > 0 && (
                <span className="icon-count">{wishlist.length}</span>
              )}
            </button>

            <div className="account-wrap">
              <button
                className="icon-button"
                aria-label="Account"
                onClick={() => {
                  if (user) {
                    setAccountOpen(!accountOpen)
                  } else {
                    setAuthOpen(true)
                  }
                }}
              >
                <User size={20} />
              </button>

              {accountOpen && user && (
                <div className="account-menu">
                  <strong>{user.full_name}</strong>
                  <small>{user.email}</small>
                  <button onClick={logout}>
                    <LogOut size={16} />
                    Logout
                  </button>
                </div>
              )}
            </div>

            <button
              className="cart-button"
              onClick={() => {
                setAccountOpen(false)
                if (user) {
                  refreshCart()
                    .then(() => setCartOpen(true))
                    .catch(() => setCartOpen(true))
                } else {
                  setAuthOpen(true)
                }
              }}
            >
              <ShoppingBag size={19} />
              <span>Cart</span>
              <span className="cart-count">{cartCount}</span>
            </button>

          </div>
        </div>
      </header>

      {/* Main page content */}
      {activePage === 'product' && selectedProduct ? (
        <ProductDetailsPage
          key={selectedProduct.id}
          product={selectedProduct}
          products={products}
          wishlist={wishlist}
          onToggleWishlist={toggleWishlist}
          onBack={openProducts}
          onSelectProduct={openProductDetails}
          onAddToCart={addToCart}
          addingId={addingId}
        />
      ) : activePage === 'orders' ? (
        <OrdersPage
          onToast={showMessage}
          onNotificationsChanged={refreshUnreadCount}
        />
      ) : activePage === 'notifications' ? (
        <NotificationsPage
          onToast={showMessage}
          onUnreadCountChange={setUnreadCount}
          onOpenOrders={() => setActivePage('orders')}
        />
      ) : (
        <main>
        <section className="hero-section container" id="home">

          <motion.div
            className="hero-copy"
            initial={{ opacity: 0, y: 35 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <div className="hero-eyebrow">
              <Sparkles size={15} />
              THE SHOPSPHERE EXPERIENCE
            </div>

            <h1>
              Make room for
              <span> better things.</span>
            </h1>

            <p>
              Discover everyday essentials, explore new favourites
              and enjoy a smoother way to shop.
            </p>

            <div className="hero-actions">
              <button className="primary-button" onClick={openProducts}>
                Explore collection
                <ArrowRight size={18} />
              </button>

              <button
                className="secondary-button"
                onClick={() => {
                  if (user) setCartOpen(true)
                  else setAuthOpen(true)
                }}
              >
                <ShoppingBag size={18} />
                My shopping bag
              </button>
            </div>

            <div className="hero-note">
              <span className="online-dot"></span>
              Your next favourite product is waiting.
            </div>
          </motion.div>

          <motion.div
            className="hero-art"
            initial={{ opacity: 0, scale: 0.8, rotate: -5 }}
            animate={{ opacity: 1, scale: 1, rotate: 0 }}
            transition={{ duration: 1 }}
          >
            <div className="hero-glow"></div>
            <div className="hero-orbit orbit-one"></div>
            <div className="hero-orbit orbit-two"></div>

            <div className="hero-center">
              <div className="hero-bag">
                <ShoppingBag size={100} strokeWidth={1.1} />
                <Sparkles className="bag-sparkle" size={28} />
              </div>
            </div>

            <div className="floating-card floating-top">
              <span className="floating-icon purple">
                <Sparkles size={19} />
              </span>
              <div>
                <strong>Find your style</strong>
                <small>Explore new favourites</small>
              </div>
            </div>

            <div className="floating-card floating-bottom">
              <span className="floating-icon cyan">
                <ShoppingBag size={19} />
              </span>
              <div>
                <strong>Shopping made simple</strong>
                <small>Everything in one place</small>
              </div>
            </div>

            <div className="hero-pill">THE NEW WAY TO SHOP ✦</div>
          </motion.div>
        </section>

        {/* Benefits */}
        <section className="features container" id="features">
          <div className="feature">
            <span><Truck size={22} /></span>
            <div>
              <strong>Simple shopping</strong>
              <small>Browse and discover products</small>
            </div>
          </div>

          <div className="feature">
            <span><ShieldCheck size={22} /></span>
            <div>
              <strong>Your account</strong>
              <small>Your cart stays linked to you</small>
            </div>
          </div>

          <div className="feature">
            <span><CreditCard size={22} /></span>
            <div>
              <strong>Easy checkout</strong>
              <small>Integrated payment flow</small>
            </div>
          </div>
        </section>

        {/* Products */}
        <section className="shop-section container" id="shop">

          <div className="section-heading">
            <div>
              <div className="section-eyebrow">THE COLLECTION</div>
              <h2>Find your next <span>favourite.</span></h2>
              <p>Explore products selected for your everyday needs.</p>
            </div>

            <div className="product-count">
              <Package size={17} />
              {visibleProducts.length} products
            </div>
          </div>

          <div className="shop-toolbar">

            <div className="filter-list">
              <button
                className={filter === 'all' ? 'filter-chip active' : 'filter-chip'}
                onClick={() => setFilter('all')}
              >
                All products
              </button>

              <button
                className={filter === 'stock' ? 'filter-chip active' : 'filter-chip'}
                onClick={() => setFilter('stock')}
              >
                In stock
              </button>

              <button
                className={filter === 'budget' ? 'filter-chip active' : 'filter-chip'}
                onClick={() => setFilter('budget')}
              >
                Under ₹1,000
              </button>

              <button
                className={filter === 'wishlist' ? 'filter-chip active' : 'filter-chip'}
                onClick={() => setFilter('wishlist')}
              >
                <Heart size={14} />
                Wishlist
              </button>
            </div>

            <select
              className="sort-select"
              value={sort}
              onChange={(event) => setSort(event.target.value)}
              aria-label="Sort products"
            >
              <option value="newest">Newest first</option>
              <option value="low">Price: Low to high</option>
              <option value="high">Price: High to low</option>
            </select>
          </div>

          {loading && (
            <div className="loading-grid">
              {[1, 2, 3, 4].map((item) => (
                <div className="skeleton-card" key={item}></div>
              ))}
            </div>
          )}

          {!loading && error && (
            <div className="empty-state">
              <Package size={42} />
              <h3>Unable to load products</h3>
              <p>{error}</p>
              <button
                className="primary-button"
                onClick={() => window.location.reload()}
              >
                Retry
              </button>
            </div>
          )}

          {!loading && !error && visibleProducts.length === 0 && (
            <div className="empty-state">
              <Package size={42} />
              <h3>No products found</h3>
              <p>Try changing your search or filters.</p>
              <button
                className="secondary-button"
                onClick={() => {
                  setSearch('')
                  setFilter('all')
                }}
              >
                Clear filters
              </button>
            </div>
          )}

          {!loading && !error && visibleProducts.length > 0 && (
            <div className="product-grid">
              {visibleProducts.map((product, index) => {
                const ProductIcon = getProductIcon(product.name)
                const isFavourite = wishlist.includes(product.id)

                return (
                  <motion.article
                    className="product-card"
                    key={product.id}
                    initial={{ opacity: 0, y: 25 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true }}
                    transition={{ delay: (index % 4) * 0.08 }}
                  >
                    <div className={`product-art art-${index % 4}`}>
                      <span className="product-stock">
                        {product.stock > 0 ? 'AVAILABLE' : 'SOLD OUT'}
                      </span>

                      <button
                        className={`favourite-button ${isFavourite ? 'selected' : ''}`}
                        aria-label="Toggle wishlist"
                        onClick={() => toggleWishlist(product.id)}
                      >
                        <Heart
                          size={19}
                          fill={isFavourite ? 'currentColor' : 'none'}
                        />
                      </button>

                      <div className="product-illustration">
  <ProductIcon size={76} strokeWidth={1.1} />
</div>

{product.image_url && (
  <img
    className="product-photo"
    src={product.image_url}
    alt={product.name}
    loading="lazy"
    onError={(event) => {
      event.currentTarget.style.display = 'none'
    }}
  />
)}

                      <span className="product-art-label">
                        SHOPSPHERE COLLECTION
                      </span>
                    </div>

                    <div className="product-info">
                      <div className="product-category">
                        {product.stock > 0
                          ? `${product.stock} in stock`
                          : 'Currently unavailable'}
                      </div>

                      <h3>{product.name}</h3>

                      <p className="product-description">
                        {product.description || 'Discover this ShopSphere product.'}
                      </p>

                      <div className="product-bottom">
                        <strong>{formatPrice(product.price)}</strong>

                        <div className="product-actions">
                          <button
                            type="button"
                            className="view-details-button"
                            onClick={() => openProductDetails(product)}
                          >
                            Details
                          </button>

                          <button
                            type="button"
                            className="add-button"
                            disabled={product.stock <= 0 || addingId === product.id}
                            onClick={() => addToCart(product)}
                          >
                            {addingId === product.id
                              ? 'Adding...'
                              : product.stock <= 0
                                ? 'Sold out'
                                : <><Plus size={17} /> Add</>}
                          </button>
                        </div>
                      </div>
                    </div>
                  </motion.article>
                )
              })}
            </div>
          )}
        </section>
        </main>
      )}

      {/* Footer */}
      <footer className="site-footer">
        <div className="container footer-inner">
          <button
            type="button"
            className="brand brand-button"
            onClick={goHome}
            style={{ border: 0, padding: 0, background: 'transparent', color: 'inherit', cursor: 'pointer' }}
            aria-label="ShopSphere home"
          >
            <span className="brand-symbol">
              <ShoppingBag size={21} />
            </span>
            <span>shop<span className="brand-highlight">sphere</span></span>
          </button>

          <p>Discover more. Shop smarter. Live better.</p>

          <span>© {new Date().getFullYear()} ShopSphere</span>
        </div>
      </footer>

      {/* Cart Drawer */}
      <AnimatePresence>
        {cartOpen && (
          <>
            <motion.div
              className="drawer-backdrop"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setCartOpen(false)}
            />

            <motion.aside
              className="cart-drawer"
              initial={{ x: '100%' }}
              animate={{ x: 0 }}
              exit={{ x: '100%' }}
              transition={{ type: 'spring', damping: 28 }}
            >
              <div className="drawer-header">
                <div>
                  <span className="section-eyebrow">YOUR BAG</span>
                  <h2>Shopping cart</h2>
                </div>

                <button
                  className="icon-button"
                  onClick={() => setCartOpen(false)}
                  aria-label="Close cart"
                >
                  <X />
                </button>
              </div>

              <div className="cart-items">
                {cart.items.length === 0 ? (
                  <div className="cart-empty">
                    <ShoppingBag size={52} />
                    <h3>Your cart is empty</h3>
                    <p>Looks like you haven't added anything yet.</p>
                    <button
                      className="primary-button"
                      onClick={() => {
                        setCartOpen(false)
                        openProducts()
                      }}
                    >
                      Explore products
                    </button>
                  </div>
                ) : (
                  cart.items.map((item) => (
                    <div className="cart-line" key={item.product_id}>
                      <div className="cart-product-icon">
                        <Package size={27} />
                      </div>

                      <div className="cart-product-details">
                        <strong>{item.product_name}</strong>
                        <span>{formatPrice(item.price)}</span>

                        <div className="quantity-control">
                          <button
                            onClick={() => updateQuantity(
                              item.product_id,
                              item.quantity - 1
                            )}
                            aria-label="Decrease quantity"
                          >
                            <Minus size={13} />
                          </button>

                          <span>{item.quantity}</span>

                          <button
                            onClick={() => updateQuantity(
                              item.product_id,
                              item.quantity + 1
                            )}
                            aria-label="Increase quantity"
                          >
                            <Plus size={13} />
                          </button>
                        </div>
                      </div>

                      <div className="cart-line-end">
                        <strong>{formatPrice(item.subtotal)}</strong>

                        <button
                          className="remove-button"
                          aria-label="Remove item"
                          onClick={() => updateQuantity(item.product_id, 0)}
                        >
                          <Trash2 size={16} />
                        </button>
                      </div>
                    </div>
                  ))
                )}
              </div>

              {cart.items.length > 0 && (
                <div className="cart-summary">
                  <div>
                    <span>Subtotal</span>
                    <strong>{formatPrice(cartTotal)}</strong>
                  </div>

                  <p>Final payment details will be shown during checkout.</p>

                  <button
                    className="primary-button checkout-button"
                    onClick={startCheckout}
                  >
                    Continue to checkout
                    <ArrowRight size={18} />
                  </button>
                </div>
              )}
            </motion.aside>
          </>
        )}
      </AnimatePresence>

      {/* Authentication Modal */}
      <AnimatePresence>
        {authOpen && (
          <motion.div
            className="modal-backdrop"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={closeAuth}
          >
            <motion.div
              className="auth-modal"
              initial={{ opacity: 0, y: 35, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 20 }}
              onClick={(event) => event.stopPropagation()}
            >
              <button
                className="modal-close"
                onClick={closeAuth}
                aria-label="Close"
              >
                <X />
              </button>

              <div className="modal-logo">
                <ShoppingBag size={26} />
              </div>

              <h2>
                {authMode === 'login' ? 'Welcome back' : 'Create your account'}
              </h2>

              <p>
                {authMode === 'login'
                  ? 'Sign in to continue your ShopSphere experience.'
                  : 'Join ShopSphere and start exploring.'}
              </p>

              <form onSubmit={handleAuth}>
                {authMode === 'register' && (
                  <label>
                    Full name
                    <input
                      type="text"
                      value={fullName}
                      onChange={(event) => {
                        setFullName(event.target.value)
                        if (authError) setAuthError('')
                      }}
                      autoComplete="name"
                      required
                      minLength={2}
                    />
                  </label>
                )}

                <label>
                  Email address
                  <input
                    type="email"
                    value={email}
                    onChange={(event) => {
                      setEmail(event.target.value)
                      if (authError) setAuthError('')
                    }}
                    autoComplete="email"
                    required
                  />
                </label>

                <label>
                  Password
                  <input
                    type="password"
                    value={password}
                    onChange={(event) => {
                      setPassword(event.target.value)
                      if (authError) setAuthError('')
                    }}
                    autoComplete={authMode === 'login' ? 'current-password' : 'new-password'}
                    required
                    minLength={8}
                  />
                </label>

                {authError && (
                  <div className="form-error">{authError}</div>
                )}

                <button
                  className="primary-button auth-submit"
                  disabled={authLoading}
                  type="submit"
                >
                  {authLoading
                    ? 'Please wait...'
                    : authMode === 'login'
                      ? 'Sign in'
                      : 'Create account'}
                  <ArrowRight size={18} />
                </button>
              </form>

              <div className="auth-switch">
                {authMode === 'login'
                  ? "Don't have an account?"
                  : 'Already have an account?'}

                <button
                  onClick={() => {
                    setAuthError('')
                    setAuthMode(
                      authMode === 'login' ? 'register' : 'login'
                    )
                  }}
                >
                  {authMode === 'login' ? 'Register' : 'Login'}
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Checkout / Payment Modal */}
      <AnimatePresence>
        {checkoutOrder && (
          <motion.div
            className="modal-backdrop"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={closePayment}
          >
            <motion.div
              className="auth-modal payment-modal"
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 20 }}
              onClick={(event) => event.stopPropagation()}
            >
              <button
                className="modal-close"
                onClick={closePayment}
                aria-label="Close"
              >
                <X />
              </button>

              {paymentStatus === 'success' ? (
                <div className="payment-result">
                  <CheckCircle2 size={60} />
                  <h2>Payment successful!</h2>
                  <p>
                    Order #{checkoutOrder.id} has been confirmed.
                  </p>
                  <button
                    className="primary-button auth-submit"
                    onClick={closePayment}
                  >
                    Continue shopping
                    <ArrowRight size={18} />
                  </button>
                </div>
              ) : (
                <>
                  <div className="modal-logo">
                    <CreditCard size={25} />
                  </div>

                  <h2>Complete your payment</h2>

                  <p>
                    Order #{checkoutOrder.id} ·{' '}
                    {formatPrice(checkoutOrder.total_amount)}
                  </p>

                  <div className="payment-options">
                    {['UPI', 'CARD', 'NET_BANKING'].map((method) => (
                      <button
                        key={method}
                        className={paymentMethod === method ? 'payment-option selected' : 'payment-option'}
                        onClick={() => setPaymentMethod(method)}
                      >
                        {method.replace('_', ' ')}
                        {paymentMethod === method && <CheckCircle2 size={17} />}
                      </button>
                    ))}
                  </div>

                  {paymentStatus === 'failed' && (
                    <div className="form-error">
                      Payment failed. Please try again.
                    </div>
                  )}

                  <button
                    className="primary-button auth-submit"
                    disabled={paymentLoading}
                    onClick={makePayment}
                  >
                    {paymentLoading ? 'Processing...' : 'Pay now'}
                    <ArrowRight size={18} />
                  </button>

                  <p className="payment-note">
                    Payment is processed using the ShopSphere mock payment gateway.
                  </p>
                </>
              )}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Toast */}
      <AnimatePresence>
        {toast && (
          <motion.div
            className="toast"
            initial={{ opacity: 0, y: 25 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 15 }}
          >
            <CheckCircle2 size={19} />
            {toast}
          </motion.div>
        )}
      </AnimatePresence>

    </div>
  )
}

export default App