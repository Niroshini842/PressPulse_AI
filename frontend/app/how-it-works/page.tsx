'use client'

import { motion } from 'framer-motion'
import { Navigation } from '@/components/navigation'
import { Footer } from '@/components/footer'
import { GlassCard } from '@/components/glass-card'
import { FadeInView, RevealSection } from '@/components/animated-text'
import { 
  Upload, 
  Scan, 
  Sparkles, 
  ArrowRight,
  Eye,
  Palette,
  Layers,
  Zap,
  Shield,
  CheckCircle2
} from 'lucide-react'
import Link from 'next/link'

const cinematicEase = [0.16, 1, 0.3, 1] as const

const steps = [
  {
    number: '01',
    icon: Upload,
    title: 'Upload Your Style',
    description: 'Share any fashion image that inspires you. It could be an outfit you love, a piece from your wardrobe, or style inspiration from anywhere.',
    details: [
      'Drag and drop or click to upload',
      'Supports JPG, PNG, WebP, and HEIC',
      'Use your camera on mobile devices',
    ],
  },
  {
    number: '02',
    icon: Scan,
    title: 'AI Analysis',
    description: 'Our advanced AI technology examines every detail of your image in seconds, creating a comprehensive understanding of your style DNA.',
    details: [
      'Color palette extraction',
      'Pattern and texture recognition',
      'Silhouette and fit analysis',
    ],
  },
  {
    number: '03',
    icon: Sparkles,
    title: 'Personalized Recommendations',
    description: 'Receive a curated selection of fashion pieces from premium brands that perfectly match your unique aesthetic preferences.',
    details: [
      'Curated from 200+ luxury brands',
      'Match scores for each recommendation',
      'Save favorites to your collection',
    ],
  },
]

const capabilities = [
  {
    icon: Eye,
    title: 'Visual Recognition',
    description: 'State-of-the-art computer vision identifies garments, accessories, and styling details with precision.',
  },
  {
    icon: Palette,
    title: 'Color Intelligence',
    description: 'Advanced color analysis determines your optimal palette and suggests complementary pieces.',
  },
  {
    icon: Layers,
    title: 'Style Profiling',
    description: 'Machine learning builds a comprehensive understanding of your aesthetic preferences over time.',
  },
  {
    icon: Zap,
    title: 'Real-Time Processing',
    description: 'Lightning-fast analysis delivers personalized recommendations in under 3 seconds.',
  },
]

const stats = [
  { value: '98%', label: 'Match Accuracy' },
  { value: '200+', label: 'Premium Brands' },
  { value: '2.5s', label: 'Analysis Time' },
  { value: '50K+', label: 'Happy Users' },
]

export default function HowItWorksPage() {
  return (
    <main className="min-h-screen bg-background">
      <Navigation />
      
      {/* Hero */}
      <section className="pt-32 pb-24 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-primary/5 via-background to-background" />
        
        <div className="relative max-w-7xl mx-auto px-6">
          <div className="max-w-3xl mx-auto text-center">
            <FadeInView>
              <p className="text-primary text-sm font-medium tracking-widest uppercase mb-4">
                The Process
              </p>
            </FadeInView>
            <FadeInView delay={0.1}>
              <h1 className="font-serif text-5xl md:text-6xl lg:text-7xl text-foreground mb-6 text-balance">
                How Luxora Works
              </h1>
            </FadeInView>
            <FadeInView delay={0.2}>
              <p className="text-lg text-muted-foreground leading-relaxed">
                Discover how our advanced AI technology transforms the way you explore 
                and find fashion that truly resonates with your personal style.
              </p>
            </FadeInView>
          </div>
        </div>
      </section>
      
      {/* Stats Bar */}
      <section className="py-12 relative border-y border-glass-border bg-secondary/30">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {stats.map((stat, index) => (
              <RevealSection key={stat.label} delay={index * 0.1}>
                <div className="text-center">
                  <motion.p 
                    className="font-serif text-3xl md:text-4xl text-primary mb-1"
                    initial={{ opacity: 0, scale: 0.8 }}
                    whileInView={{ opacity: 1, scale: 1 }}
                    viewport={{ once: true }}
                    transition={{ duration: 0.8, delay: index * 0.1, ease: cinematicEase }}
                  >
                    {stat.value}
                  </motion.p>
                  <p className="text-sm text-muted-foreground">{stat.label}</p>
                </div>
              </RevealSection>
            ))}
          </div>
        </div>
      </section>
      
      {/* Steps */}
      <section className="py-24 relative">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-20">
            <FadeInView>
              <p className="text-primary text-sm font-medium tracking-widest uppercase mb-4">
                Three Simple Steps
              </p>
            </FadeInView>
            <FadeInView delay={0.1}>
              <h2 className="font-serif text-4xl md:text-5xl text-foreground">
                Your Style Journey
              </h2>
            </FadeInView>
          </div>
          
          <div className="space-y-24">
            {steps.map((step, index) => (
              <RevealSection key={step.number} delay={index * 0.1}>
                <div className={`grid lg:grid-cols-2 gap-12 items-center ${index % 2 === 1 ? 'lg:flex-row-reverse' : ''}`}>
                  <motion.div
                    initial={{ opacity: 0, x: index % 2 === 0 ? -40 : 40 }}
                    whileInView={{ opacity: 1, x: 0 }}
                    viewport={{ once: true }}
                    transition={{ duration: 1, ease: cinematicEase }}
                    className={index % 2 === 1 ? 'lg:order-2' : ''}
                  >
                    <div className="flex items-start gap-6 mb-6">
                      <span className="font-serif text-6xl md:text-7xl text-primary/20">{step.number}</span>
                      <div className="pt-4">
                        <h3 className="font-serif text-3xl md:text-4xl text-foreground mb-4">
                          {step.title}
                        </h3>
                        <p className="text-muted-foreground leading-relaxed text-lg">
                          {step.description}
                        </p>
                      </div>
                    </div>
                    
                    <div className="ml-0 md:ml-20 space-y-3">
                      {step.details.map((detail, i) => (
                        <motion.div
                          key={i}
                          initial={{ opacity: 0, x: -20 }}
                          whileInView={{ opacity: 1, x: 0 }}
                          viewport={{ once: true }}
                          transition={{ delay: 0.3 + i * 0.1, duration: 0.6, ease: cinematicEase }}
                          className="flex items-center gap-3"
                        >
                          <CheckCircle2 className="w-5 h-5 text-primary flex-shrink-0" />
                          <span className="text-muted-foreground">{detail}</span>
                        </motion.div>
                      ))}
                    </div>
                  </motion.div>
                  
                  <motion.div
                    initial={{ opacity: 0, x: index % 2 === 0 ? 40 : -40 }}
                    whileInView={{ opacity: 1, x: 0 }}
                    viewport={{ once: true }}
                    transition={{ duration: 1, delay: 0.2, ease: cinematicEase }}
                    className={index % 2 === 1 ? 'lg:order-1' : ''}
                  >
                    <GlassCard className="p-8 md:p-12 aspect-square flex items-center justify-center" interactive={false}>
                      <div className="relative">
                        <motion.div
                          animate={{ 
                            scale: [1, 1.1, 1],
                            opacity: [0.3, 0.5, 0.3],
                          }}
                          transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
                          className="absolute inset-0 bg-primary/20 rounded-full blur-3xl"
                        />
                        <div className="relative p-8 md:p-12 rounded-full bg-primary/10 border border-primary/30">
                          <step.icon className="w-16 h-16 md:w-24 md:h-24 text-primary" />
                        </div>
                      </div>
                    </GlassCard>
                  </motion.div>
                </div>
              </RevealSection>
            ))}
          </div>
        </div>
      </section>
      
      {/* Technology */}
      <section className="py-24 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-background via-secondary/30 to-background" />
        
        <div className="relative max-w-7xl mx-auto px-6">
          <div className="text-center mb-16">
            <FadeInView>
              <p className="text-primary text-sm font-medium tracking-widest uppercase mb-4">
                Advanced Technology
              </p>
            </FadeInView>
            <FadeInView delay={0.1}>
              <h2 className="font-serif text-4xl md:text-5xl text-foreground mb-6">
                Powered by Intelligence
              </h2>
            </FadeInView>
            <FadeInView delay={0.2}>
              <p className="text-muted-foreground max-w-2xl mx-auto leading-relaxed">
                Our AI leverages cutting-edge machine learning and computer vision to deliver 
                unparalleled accuracy in style analysis and recommendations.
              </p>
            </FadeInView>
          </div>
          
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {capabilities.map((cap, index) => (
              <RevealSection key={cap.title} delay={index * 0.1}>
                <motion.div
                  whileHover={{ y: -6 }}
                  transition={{ duration: 0.6, ease: cinematicEase }}
                >
                  <GlassCard className="p-6 h-full" interactive={false}>
                    <div className="p-3 rounded-xl bg-primary/10 border border-primary/20 w-fit mb-4">
                      <cap.icon className="w-6 h-6 text-primary" />
                    </div>
                    <h3 className="font-medium text-lg text-foreground mb-2">
                      {cap.title}
                    </h3>
                    <p className="text-sm text-muted-foreground leading-relaxed">
                      {cap.description}
                    </p>
                  </GlassCard>
                </motion.div>
              </RevealSection>
            ))}
          </div>
        </div>
      </section>
      
      {/* Privacy Section */}
      <section className="py-24 relative">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            <RevealSection>
              <div>
                <p className="text-primary text-sm font-medium tracking-widest uppercase mb-4">
                  Your Privacy Matters
                </p>
                <h2 className="font-serif text-4xl md:text-5xl text-foreground mb-6">
                  Secure by Design
                </h2>
                <p className="text-muted-foreground leading-relaxed mb-8">
                  We take your privacy seriously. All images and data are encrypted, 
                  processed securely, and never shared with third parties. Your style 
                  journey remains completely private.
                </p>
                
                <div className="space-y-4">
                  {[
                    'End-to-end encryption for all uploads',
                    'Images processed and deleted after analysis',
                    'No data sharing with third parties',
                    'GDPR and CCPA compliant',
                  ].map((item, i) => (
                    <motion.div
                      key={i}
                      initial={{ opacity: 0, x: -20 }}
                      whileInView={{ opacity: 1, x: 0 }}
                      viewport={{ once: true }}
                      transition={{ delay: 0.2 + i * 0.1, duration: 0.6, ease: cinematicEase }}
                      className="flex items-center gap-3"
                    >
                      <Shield className="w-5 h-5 text-primary flex-shrink-0" />
                      <span className="text-foreground">{item}</span>
                    </motion.div>
                  ))}
                </div>
              </div>
            </RevealSection>
            
            <RevealSection delay={0.2}>
              <GlassCard className="p-8 md:p-12" interactive={false}>
                <div className="aspect-square flex items-center justify-center">
                  <div className="relative">
                    <motion.div
                      animate={{ rotate: 360 }}
                      transition={{ duration: 30, repeat: Infinity, ease: "linear" }}
                      className="absolute inset-0"
                    >
                      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-3 h-3 bg-primary rounded-full" />
                      <div className="absolute bottom-0 left-1/2 -translate-x-1/2 w-3 h-3 bg-primary/50 rounded-full" />
                      <div className="absolute left-0 top-1/2 -translate-y-1/2 w-3 h-3 bg-primary/30 rounded-full" />
                      <div className="absolute right-0 top-1/2 -translate-y-1/2 w-3 h-3 bg-primary/70 rounded-full" />
                    </motion.div>
                    <div className="w-40 h-40 md:w-56 md:h-56 rounded-full border border-glass-border flex items-center justify-center">
                      <div className="w-32 h-32 md:w-44 md:h-44 rounded-full border border-primary/30 flex items-center justify-center">
                        <div className="p-6 md:p-8 rounded-full bg-primary/10">
                          <Shield className="w-12 h-12 md:w-16 md:h-16 text-primary" />
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </GlassCard>
            </RevealSection>
          </div>
        </div>
      </section>
      
      {/* CTA */}
      <section className="py-24 relative">
        <div className="absolute inset-0 bg-gradient-to-b from-background via-primary/5 to-background" />
        
        <div className="relative max-w-4xl mx-auto px-6 text-center">
          <RevealSection>
            <h2 className="font-serif text-4xl md:text-5xl text-foreground mb-6 text-balance">
              Ready to Discover Your Style?
            </h2>
            <p className="text-lg text-muted-foreground mb-10 leading-relaxed max-w-2xl mx-auto">
              Experience the future of fashion discovery. Upload your first image and 
              let our AI curate your perfect wardrobe.
            </p>
            
            <Link href="/discover">
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                transition={{ duration: 0.5, ease: cinematicEase }}
                className="inline-flex items-center gap-3 px-10 py-4 rounded-full bg-primary text-primary-foreground font-medium hover:shadow-[0_0_60px_rgba(212,175,55,0.3)] transition-shadow duration-700"
              >
                Start Discovering
                <ArrowRight className="w-5 h-5" />
              </motion.button>
            </Link>
          </RevealSection>
        </div>
      </section>
      
      <Footer />
    </main>
  )
}
