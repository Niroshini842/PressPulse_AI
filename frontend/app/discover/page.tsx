'use client'

import { useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Navigation } from '@/components/navigation'
import { Footer } from '@/components/footer'
import { ImageUpload } from '@/components/image-upload'
import { RecommendationCard, type Recommendation } from '@/components/recommendation-card'
import { FadeInView, RevealSection } from '@/components/animated-text'
import { GlassCard } from '@/components/glass-card'
import { Sparkles, Scan, Palette, ArrowRight } from 'lucide-react'
import Link from 'next/link'

const cinematicEase = [0.16, 1, 0.3, 1] as const

const mockRecommendations: Recommendation[] = [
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
]

const features = [
  {
    icon: Scan,
    title: 'Style Analysis',
    description: 'Advanced AI examines every detail of your image',
  },
  {
    icon: Palette,
    title: 'Color Matching',
    description: 'Identifies your optimal color palette',
  },
  {
    icon: Sparkles,
    title: 'Smart Curation',
    description: 'Personalized recommendations from 200+ brands',
  },
]

export default function DiscoverPage() {
  const [uploadedImage, setUploadedImage] = useState<string | null>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [recommendations, setRecommendations] = useState<Recommendation[]>([])

  const handleImageUpload = useCallback((file: File) => {
    const url = URL.createObjectURL(file)
    setUploadedImage(url)
    setIsAnalyzing(true)
    setRecommendations([])
    
    // Simulate AI analysis
    setTimeout(() => {
      setIsAnalyzing(false)
      setRecommendations(mockRecommendations)
    }, 4000)
  }, [])

  const handleClear = useCallback(() => {
    if (uploadedImage) {
      URL.revokeObjectURL(uploadedImage)
    }
    setUploadedImage(null)
    setIsAnalyzing(false)
    setRecommendations([])
  }, [uploadedImage])

  return (
    <main className="min-h-screen bg-background">
      <Navigation />
      
      {/* Hero */}
      <section className="pt-32 pb-16 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-primary/5 via-background to-background" />
        
        <div className="relative max-w-7xl mx-auto px-6">
          <div className="max-w-3xl mx-auto text-center mb-12">
            <FadeInView>
              <p className="text-primary text-sm font-medium tracking-widest uppercase mb-4">
                AI-Powered Discovery
              </p>
            </FadeInView>
            <FadeInView delay={0.1}>
              <h1 className="font-serif text-5xl md:text-6xl lg:text-7xl text-foreground mb-6 text-balance">
                Discover Your Style
              </h1>
            </FadeInView>
            <FadeInView delay={0.2}>
              <p className="text-lg text-muted-foreground leading-relaxed">
                Upload any fashion image and let our AI curate personalized recommendations 
                that match your unique aesthetic
              </p>
            </FadeInView>
          </div>
          
          {/* Feature pills */}
          <FadeInView delay={0.3}>
            <div className="flex flex-wrap justify-center gap-4 mb-16">
              {features.map((feature, index) => (
                <motion.div
                  key={feature.title}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 + index * 0.1, duration: 0.8, ease: cinematicEase }}
                >
                  <GlassCard className="px-5 py-3 flex items-center gap-3" interactive={false}>
                    <feature.icon className="w-4 h-4 text-primary" />
                    <div>
                      <p className="text-sm font-medium text-foreground">{feature.title}</p>
                      <p className="text-xs text-muted-foreground">{feature.description}</p>
                    </div>
                  </GlassCard>
                </motion.div>
              ))}
            </div>
          </FadeInView>
        </div>
      </section>
      
      {/* Upload Section */}
      <section className="py-8 relative">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid lg:grid-cols-2 gap-12 items-start">
            {/* Upload Area */}
            <div>
              <RevealSection>
                <ImageUpload
                  onUpload={handleImageUpload}
                  onClear={handleClear}
                  previewUrl={uploadedImage}
                  isAnalyzing={isAnalyzing}
                />
              </RevealSection>
            </div>
            
            {/* Results or Instructions */}
            <div>
              <AnimatePresence mode="wait">
                {recommendations.length > 0 ? (
                  <motion.div
                    key="results"
                    initial={{ opacity: 0, x: 30 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -30 }}
                    transition={{ duration: 0.8, ease: cinematicEase }}
                  >
                    <div className="flex items-center justify-between mb-6">
                      <div>
                        <p className="text-primary text-sm font-medium tracking-widest uppercase mb-1">
                          Curated For You
                        </p>
                        <h2 className="font-serif text-2xl md:text-3xl text-foreground">
                          Your Recommendations
                        </h2>
                      </div>
                      <Link href="/collections">
                        <motion.button
                          whileHover={{ scale: 1.02, x: 4 }}
                          whileTap={{ scale: 0.98 }}
                          transition={{ duration: 0.4, ease: cinematicEase }}
                          className="flex items-center gap-2 text-sm text-primary hover:text-foreground transition-colors duration-500"
                        >
                          View All
                          <ArrowRight className="w-4 h-4" />
                        </motion.button>
                      </Link>
                    </div>
                    
                    <div className="grid grid-cols-2 gap-4">
                      {recommendations.slice(0, 4).map((rec, index) => (
                        <RecommendationCard key={rec.id} recommendation={rec} index={index} />
                      ))}
                    </div>
                    
                    <motion.div
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.5, duration: 0.8, ease: cinematicEase }}
                      className="mt-8"
                    >
                      <Link href="/collections">
                        <motion.button
                          whileHover={{ scale: 1.02 }}
                          whileTap={{ scale: 0.98 }}
                          transition={{ duration: 0.5, ease: cinematicEase }}
                          className="w-full py-4 rounded-full bg-primary text-primary-foreground font-medium hover:shadow-[0_0_50px_rgba(212,175,55,0.25)] transition-shadow duration-700"
                        >
                          Explore Full Collection
                        </motion.button>
                      </Link>
                    </motion.div>
                  </motion.div>
                ) : (
                  <motion.div
                    key="instructions"
                    initial={{ opacity: 0, x: 30 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -30 }}
                    transition={{ duration: 0.8, ease: cinematicEase }}
                    className="h-full flex flex-col justify-center"
                  >
                    <div className="space-y-8">
                      <div>
                        <p className="text-primary text-sm font-medium tracking-widest uppercase mb-4">
                          How It Works
                        </p>
                        <h2 className="font-serif text-3xl md:text-4xl text-foreground mb-4">
                          Three Simple Steps
                        </h2>
                        <p className="text-muted-foreground leading-relaxed">
                          Our AI technology analyzes your style preferences in seconds
                        </p>
                      </div>
                      
                      <div className="space-y-6">
                        {[
                          { step: '01', title: 'Upload Your Look', description: 'Share any fashion image that inspires you or represents your style' },
                          { step: '02', title: 'AI Analysis', description: 'Our technology examines colors, patterns, silhouettes, and textures' },
                          { step: '03', title: 'Get Recommendations', description: 'Receive curated pieces from premium brands that match your aesthetic' },
                        ].map((item, index) => (
                          <motion.div
                            key={item.step}
                            initial={{ opacity: 0, x: 20 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: 0.3 + index * 0.15, duration: 0.8, ease: cinematicEase }}
                            className="flex items-start gap-5"
                          >
                            <span className="font-serif text-3xl text-primary/40">{item.step}</span>
                            <div>
                              <h3 className="font-medium text-foreground mb-1">{item.title}</h3>
                              <p className="text-sm text-muted-foreground">{item.description}</p>
                            </div>
                          </motion.div>
                        ))}
                      </div>
                      
                      <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.8, duration: 0.8, ease: cinematicEase }}
                      >
                        <Link href="/how-it-works">
                          <motion.button
                            whileHover={{ scale: 1.02 }}
                            whileTap={{ scale: 0.98 }}
                            transition={{ duration: 0.5, ease: cinematicEase }}
                            className="px-8 py-3 rounded-full border border-glass-border text-foreground hover:border-primary/50 hover:text-primary transition-all duration-500"
                          >
                            Learn More
                          </motion.button>
                        </Link>
                      </motion.div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>
      </section>
      
      {/* Bottom CTA */}
      <section className="py-24 relative">
        <div className="absolute inset-0 bg-gradient-to-b from-background via-secondary/20 to-background" />
        
        <div className="relative max-w-4xl mx-auto px-6 text-center">
          <RevealSection>
            <GlassCard className="p-12 md:p-16" interactive={false}>
              <h2 className="font-serif text-3xl md:text-4xl lg:text-5xl text-foreground mb-4 text-balance">
                Ready to Explore More?
              </h2>
              <p className="text-muted-foreground mb-8 leading-relaxed max-w-xl mx-auto">
                Browse our complete collection of curated fashion pieces from the world&apos;s most prestigious designers.
              </p>
              <Link href="/collections">
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  transition={{ duration: 0.5, ease: cinematicEase }}
                  className="px-10 py-4 rounded-full bg-primary text-primary-foreground font-medium hover:shadow-[0_0_60px_rgba(212,175,55,0.3)] transition-shadow duration-700"
                >
                  View Collections
                </motion.button>
              </Link>
            </GlassCard>
          </RevealSection>
        </div>
      </section>
      
      <Footer />
    </main>
  )
}
