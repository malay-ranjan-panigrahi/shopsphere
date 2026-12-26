import { useEffect, useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Heart,
  Minus,
  Package,
  Plus,
  ShieldCheck,
  ShoppingBag,
  Truck,
} from 'lucide-react'

import api from '../lib/api'
import './ProductDetailsPage.css'

const formatPrice = (value) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  }).format(Number(value || 0))

function getProductIcon(name = '') {
  const value = name.toLowerCase()
  if (value.includes('headphone') || value.includes('audio') || value.includes('speaker')) return 'audio'
  if (value.includes('phone') || value.includes('mobile')) return 'mobile'
  if (value.includes('watch')) return 'watch'
  if (value.includes('camera') || value.includes('webcam')) return 'camera'
  if (value.includes('game') || value.includes('controller')) return 'gaming'
  if (value.includes('laptop') || value.includes('computer') || value.includes('keyboard')) return 'computer'
  if (value.includes('mouse')) return 'mouse'
  return 'general'
}

function ProductVisual({ name, imageUrl }) {
  const [imageFailed, setImageFailed] = useState(false)
  const kind = getProductIcon(name)

  const symbol = {
    audio: '♫',
    mobile: '▯',
    watch: '◷',
    camera: '◎',
    gaming: '⌘',
    computer: '▱',
    mouse: '◉',
    general: '✦',
  }[kind]

  const showImage = Boolean(imageUrl) && !imageFailed

  return (
    <div
      className={`detail-visual ${showImage ? 'detail-visual-has-image' : `detail-visual-${kind}`}`}
      aria-label={`${name} product image`}
    >
      {showImage ? (
        <img
          className="detail-product-image"
          src={imageUrl}
          alt={name}
          onError={() => setImageFailed(true)}
        />
      ) : (
        <>
          <div className="detail-visual-orbit detail-orbit-one" />
          <div className="detail-visual-orbit detail-orbit-two" />

          <motion.div
            className="detail-visual-symbol"
            initial={{ opacity: 0, scale: 0.75, rotate: -12 }}
            animate={{ opacity: 1, scale: 1, rotate: 0 }}
            transition={{ duration: 0.55, ease: 'easeOut' }}
          >
            {symbol}
          </motion.div>

          <span className="detail-visual-caption">
            SHOPSPHERE COLLECTION
          </span>
        </>
      )}
    </div>
  )
}

export default function ProductDetailsPage({
  product: initialProduct,
  products = [],
  onBack,
  onSelectProduct,
  onAddToCart,
  addingId,
  wishlist = [],
  onToggleWishlist,
}) {
  const [product, setProduct] = useState(initialProduct)
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState('')
  const [quantity, setQuantity] = useState(1)
  const favourite = wishlist.includes(initialProduct.id)

  useEffect(() => {
    let active = true

    const loadProduct = async () => {
      try {
        const response = await api.get(`/products/${initialProduct.id}`)
        if (active) setProduct(response.data)
      } catch (error) {
        if (active) {
          setLoadError(
            error.response?.data?.detail ||
            'Could not refresh product details. Showing the available catalogue information.'
          )
        }
      } finally {
        if (active) setLoading(false)
      }
    }

    loadProduct()
    return () => {
      active = false
    }
  }, [initialProduct.id])

  const relatedProducts = useMemo(
    () => products.filter((item) => item.id !== product.id && item.is_active).slice(0, 4),
    [products, product.id]
  )

  const canAdd = product.stock > 0 && product.is_active !== false
  const total = Number(product.price || 0) * quantity

  const handleQuantity = (next) => {
    setQuantity(Math.max(1, Math.min(Number(product.stock) || 1, next)))
  }

  return (
    <main className="product-detail-page container">
      <div className="product-detail-topbar">
        <button type="button" className="detail-back-button" onClick={onBack}>
          <ArrowLeft size={17} />
          Back to shop
        </button>
        <span className="detail-breadcrumb">Shop <span>/</span> Product details</span>
      </div>

      {loadError && <div className="detail-info-banner">{loadError}</div>}

      <section className="product-detail-layout">
        <motion.div
          className="product-detail-gallery"
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.45 }}
        >
          <ProductVisual
  name={product.name}
  imageUrl={product.image_url}
/>
          <div className="detail-gallery-note">
            <Package size={15} />
            <span>Product ID: #{product.id}</span>
          </div>
        </motion.div>

        <motion.div
          className="product-detail-info"
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.45, delay: 0.08 }}
        >
          <div className="detail-kicker">SHOPSPHERE / EVERYDAY ESSENTIALS</div>
          <div className="detail-stock-line">
            <span className={canAdd ? 'detail-stock-dot in-stock' : 'detail-stock-dot out-stock'} />
            {canAdd ? `${product.stock} units available` : 'Currently unavailable'}
            {loading && <span className="detail-refreshing">Updating…</span>}
          </div>

          <h1>{product.name}</h1>
          <div className="detail-price">{formatPrice(product.price)}</div>

          <p className="detail-description">
            {product.description?.trim() || 'A carefully selected ShopSphere product for your everyday needs.'}
          </p>

          <div className="detail-divider" />

          <div className="detail-quantity-row">
            <span>Quantity</span>
            <div className="detail-quantity-control">
              <button
                type="button"
                aria-label="Decrease quantity"
                disabled={!canAdd || quantity <= 1}
                onClick={() => handleQuantity(quantity - 1)}
              >
                <Minus size={15} />
              </button>
              <strong>{quantity}</strong>
              <button
                type="button"
                aria-label="Increase quantity"
                disabled={!canAdd || quantity >= product.stock}
                onClick={() => handleQuantity(quantity + 1)}
              >
                <Plus size={15} />
              </button>
            </div>
          </div>

          <div className="detail-total-row">
            <span>Estimated total</span>
            <strong>{formatPrice(total)}</strong>
          </div>

          <div className="detail-action-row">
            <button
              type="button"
              className="primary-button detail-add-button"
              disabled={!canAdd || addingId === product.id}
              onClick={() => onAddToCart(product, quantity)}
            >
              <ShoppingBag size={18} />
              {addingId === product.id ? 'Adding to cart…' : canAdd ? 'Add to cart' : 'Out of stock'}
            </button>
            <button
              type="button"
              className={`detail-wishlist-button ${favourite ? 'selected' : ''}`}
              onClick={() => onToggleWishlist?.(product.id)}
              aria-label={favourite ? 'Remove from saved items' : 'Save product'}
              title={favourite ? 'Remove from wishlist' : 'Add to wishlist'}
            >
              <Heart size={19} fill={favourite ? 'currentColor' : 'none'} />
            </button>
          </div>

          <div className="detail-assurances">
            <div><Truck size={18} /><span>Delivery details at checkout</span></div>
            <div><ShieldCheck size={18} /><span>Secure account-based checkout</span></div>
            <div><CheckCircle2 size={18} /><span>Live stock from ShopSphere</span></div>
          </div>
        </motion.div>
      </section>

      <section className="product-description-panel">
        <div>
          <span className="section-eyebrow">PRODUCT INFORMATION</span>
          <h2>About this product</h2>
        </div>
        <p>{product.description?.trim() || 'No additional product description has been provided yet.'}</p>
        <div className="product-data-grid">
          <div><span>Product</span><strong>{product.name}</strong></div>
          <div><span>Availability</span><strong>{canAdd ? 'In stock' : 'Out of stock'}</strong></div>
          <div><span>Available quantity</span><strong>{product.stock}</strong></div>
          <div><span>Listed on</span><strong>{product.created_at ? new Date(product.created_at).toLocaleDateString('en-IN') : '—'}</strong></div>
        </div>
      </section>

      {relatedProducts.length > 0 && (
        <section className="detail-related-section">
          <div className="detail-related-heading">
            <div>
              <span className="section-eyebrow">MORE TO EXPLORE</span>
              <h2>You may also like<span>.</span></h2>
            </div>
            <button type="button" className="detail-back-button" onClick={onBack}>
              Browse all <ArrowRight size={16} />
            </button>
          </div>

          <div className="detail-related-grid">
            <AnimatePresence initial={false}>
              {relatedProducts.map((item, index) => (
                <motion.button
                  type="button"
                  className="detail-related-card"
                  key={item.id}
                  onClick={() => onSelectProduct(item)}
                  initial={{ opacity: 0, y: 12 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  transition={{ delay: index * 0.04 }}
                ><span className="related-card-image-wrap">
  <span className="related-card-icon">✦</span>

  {item.image_url && (
    <img
      className="related-card-image"
      src={item.image_url}
      alt={item.name}
      loading="lazy"
      onError={(event) => {
        event.currentTarget.style.display = 'none'
      }}
    />
  )}
</span>

                  <span className="related-card-name">{item.name}</span>
                  <strong>{formatPrice(item.price)}</strong>
                </motion.button>
              ))}
            </AnimatePresence>
          </div>
        </section>
      )}
    </main>
  )
}
