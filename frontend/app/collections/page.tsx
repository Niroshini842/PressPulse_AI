'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Navigation } from '@/components/navigation'
import { Footer } from '@/components/footer'
import { GlassCard } from '@/components/glass-card'
import { RecommendationCard, type Recommendation } from '@/components/recommendation-card'
import { FadeInView } from '@/components/animated-text'
import { cn } from '@/lib/utils'

const cinematicEase = [0.16, 1, 0.3, 1]

const categories = [
  { id: 'all', label: 'All' },
  { id: 'outerwear', label: 'Outerwear' },
  { id: 'tops', label: 'Tops' },
  { id: 'bottoms', label: 'Bottoms' },
  { id: 'accessories', label: 'Accessories' },
  { id: 'footwear', label: 'Footwear' },
  { id: 'jewelry', label: 'Jewelry' },
]

const collections: Recommendation[] = [
  {
    id: '1',
    name: 'Tailored Wool Blazer',
    brand: 'Loro Piana',
    image: 'https://images.unsplash.com/photo-1594938298603-c8148c4dae35?w=600&h=800&fit=crop',
    category: 'Outerwear',
    matchScore: 98,
  },
  {
    id: '2',
    name: 'Silk Charmeuse Blouse',
    brand: 'The Row',
    image: 'https://images.unsplash.com/photo-1485968579580-b6d095142e6e?w=600&h=800&fit=crop',
    category: 'Tops',
    matchScore: 95,
  },
  {
    id: '3',
    name: 'High-Rise Trousers',
    brand: 'Brunello Cucinelli',
    image: 'https://images.unsplash.com/photo-1506629082955-511b1aa562c8?w=600&h=800&fit=crop',
    category: 'Bottoms',
    matchScore: 92,
  },
  {
    id: '4',
    name: 'Leather Tote Bag',
    brand: 'Bottega Veneta',
    image: 'https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&h=800&fit=crop',
    category: 'Accessories',
    matchScore: 89,
  },
  {
    id: '5',
    name: 'Cashmere Sweater',
    brand: 'Jil Sander',
    image: 'https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=600&h=800&fit=crop',
    category: 'Tops',
    matchScore: 94,
  },
  {
    id: '6',
    name: 'Suede Ankle Boots',
    brand: 'Celine',
    image: 'https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=600&h=800&fit=crop',
    category: 'Footwear',
    matchScore: 88,
  },
  {
    id: '7',
    name: 'Pleated Midi Skirt',
    brand: 'Max Mara',
    image: 'https://images.unsplash.com/photo-1583496661160-fb5886a0uj8e?w=600&h=800&fit=crop',
    category: 'Bottoms',
    matchScore: 91,
  },
  {
    id: '8',
    name: 'Statement Earrings',
    brand: 'Dior',
    image: 'https://images.unsplash.com/photo-1535632066927-ab7c9ab60908?w=600&h=800&fit=crop',
    category: 'Jewelry',
    matchScore: 86,
  },
  {
    id: '9',
    name: 'Wool Overcoat',
    brand: 'Burberry',
    image: 'https://images.unsplash.com/photo-1539533018447-63fcce2678e3?w=600&h=800&fit=crop',
    category: 'Outerwear',
    matchScore: 93,
  },
  {
    id: '10',
    name: 'Leather Loafers',
    brand: 'Gucci',
    image: 'https://images.unsplash.com/photo-1614252369475-531eba835eb1?w=600&h=800&fit=crop',
    category: 'Footwear',
    matchScore: 90,
  },
  {
    id: '11',
    name: 'Silk Scarf',
    brand: 'Hermes',
    image: 'https://images.unsplash.com/photo-1584917865442-de89df76afd3?w=600&h=800&fit=crop',
    category: 'Accessories',
    matchScore: 87,
  },
  {
    id: '12',
    name: 'Pearl Necklace',
    brand: 'Mikimoto',
    image: 'https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?w=600&h=800&fit=crop',
    category: 'Jewelry',
    matchScore: 85,
  },
]

export default function CollectionsPage() {
  const [activeCategory, setActiveCategory] = useState('all')
  
  const filteredCollections = activeCategory === 'all' 
    ? collections 
    : collections.filter(item => item.category.toLowerCase() === activeCategory)
  
  return (
    <main className="min-h-screen bg-background">
      <Navigation />
      
      {/* Hero */}
      <section className="pt-32 pb-16 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-primary/5 via-background to-background" />
        
        <div className="relative max-w-7xl mx-auto px-6">
          <FadeInView>
            <p className="text-primary text-sm font-medium tracking-widest uppercase mb-4 text-center">
              Discover
            </p>
          </FadeInView>
          <FadeInView delay={0.1}>
            <h1 className="font-serif text-5xl md:text-6xl lg:text-7xl text-foreground text-center mb-6 text-balance">
              Collections
            </h1>
          </FadeInView>
          <FadeInView delay={0.2}>
            <p className="text-lg text-muted-foreground text-center max-w-2xl mx-auto leading-relaxed">
              Explore our curated selection of premium fashion pieces from the world&apos;s most coveted designers
            </p>
          </FadeInView>
        </div>
      </section>
      
      {/* Filter */}
      <section className="py-8 sticky top-16 z-30 bg-background/80 backdrop-blur-xl border-b border-glass-border">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex items-center gap-2 overflow-x-auto pb-2 scrollbar-hide">
            {categories.map((category) => (
              <motion.button
                key={category.id}
                onClick={() => setActiveCategory(category.id)}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                transition={{ duration: 0.4, ease: cinematicEase }}
                className={cn(
                  "px-5 py-2.5 rounded-full text-sm font-medium whitespace-nowrap transition-all duration-500",
                  activeCategory === category.id
                    ? "bg-primary text-primary-foreground"
                    : "bg-secondary border border-glass-border text-muted-foreground hover:text-foreground hover:border-primary/30"
                )}
              >
                {category.label}
              </motion.button>
            ))}
          </div>
        </div>
      </section>
      
      {/* Grid */}
      <section className="py-16">
        <div className="max-w-7xl mx-auto px-6">
          <AnimatePresence mode="wait">
            <motion.div
              key={activeCategory}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.6, ease: cinematicEase }}
              className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6"
            >
              {filteredCollections.map((item, index) => (
                <RecommendationCard key={item.id} recommendation={item} index={index} />
              ))}
            </motion.div>
          </AnimatePresence>
          
          {filteredCollections.length === 0 && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="text-center py-20"
            >
              <p className="text-muted-foreground">No items found in this category.</p>
            </motion.div>
          )}
        </div>
      </section>
      
      {/* CTA */}
      <section className="py-24 relative">
        <div className="absolute inset-0 bg-gradient-to-b from-background via-secondary/30 to-background" />
        <div className="relative max-w-3xl mx-auto px-6 text-center">
          <FadeInView>
            <GlassCard className="p-12" interactive={false}>
              <h2 className="font-serif text-3xl md:text-4xl text-foreground mb-4">
                Get Personalized Recommendations
              </h2>
              <p className="text-muted-foreground mb-8 leading-relaxed">
                Upload your style and let our AI curate a collection tailored specifically to your aesthetic preferences.
              </p>
              <motion.a
                href="/discover"
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                transition={{ duration: 0.5, ease: cinematicEase }}
                className="inline-block px-8 py-4 rounded-full bg-primary text-primary-foreground font-medium hover:shadow-[0_0_50px_rgba(212,175,55,0.25)] transition-shadow duration-700"
              >
                Start Discovering
              </motion.a>
            </GlassCard>
          </FadeInView>
        </div>
      </section>
      
      <Footer />
    </main>
  )
}
