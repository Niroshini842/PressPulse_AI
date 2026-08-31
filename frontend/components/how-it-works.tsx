'use client'

import { motion } from 'framer-motion'
import { GlassCard } from './glass-card'
import { Sparkles, Scan, Wand2 } from 'lucide-react'

const cinematicEase = [0.16, 1, 0.3, 1]

const steps = [
  {
    icon: Scan,
    number: '01',
    title: 'Upload Your Look',
    description: 'Share a photo of your outfit, a piece you love, or a style that inspires you. Our AI begins its analysis instantly.',
  },
  {
    icon: Sparkles,
    number: '02',
    title: 'AI Style Analysis',
    description: 'Our advanced AI deconstructs colors, patterns, silhouettes, and textures to understand your unique aesthetic DNA.',
  },
  {
    icon: Wand2,
    number: '03',
    title: 'Curated Recommendations',
    description: 'Receive a personalized collection of fashion pieces from premium brands that perfectly complement your style.',
  },
]

export function HowItWorks() {
  return (
    <section id="how-it-works" className="py-32 relative overflow-hidden">
      {/* Background elements */}
      <div className="absolute inset-0 bg-gradient-to-b from-background via-secondary/20 to-background" />
      
      <div className="relative max-w-7xl mx-auto px-6">
        {/* Section header */}
        <div className="text-center mb-20">
          <motion.p
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 1, ease: cinematicEase }}
            className="text-primary text-sm font-medium tracking-widest uppercase mb-4"
          >
            The Process
          </motion.p>
          <motion.h2
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 1, delay: 0.1, ease: cinematicEase }}
            className="font-serif text-4xl md:text-5xl text-foreground mb-6 text-balance"
          >
            Intelligence Meets Elegance
          </motion.h2>
          <motion.p
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 1, delay: 0.2, ease: cinematicEase }}
            className="text-muted-foreground max-w-2xl mx-auto leading-relaxed"
          >
            Three effortless steps to discover fashion pieces that resonate with your personal style
          </motion.p>
        </div>
        
        {/* Steps */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {steps.map((step, index) => (
            <motion.div
              key={step.number}
              initial={{ opacity: 0, y: 60 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 1.2, delay: index * 0.2, ease: cinematicEase }}
            >
              <GlassCard className="p-8 h-full" interactive={false}>
                {/* Number */}
                <div className="flex items-center justify-between mb-8">
                  <span className="font-serif text-5xl text-primary/30 font-light">
                    {step.number}
                  </span>
                  <motion.div 
                    initial={{ scale: 0.8, opacity: 0 }}
                    whileInView={{ scale: 1, opacity: 1 }}
                    viewport={{ once: true }}
                    transition={{ duration: 0.8, delay: index * 0.2 + 0.3, ease: cinematicEase }}
                    className="p-3 rounded-xl bg-primary/10 border border-primary/20"
                  >
                    <step.icon className="w-6 h-6 text-primary" />
                  </motion.div>
                </div>
                
                {/* Content */}
                <h3 className="font-serif text-2xl text-foreground mb-4">
                  {step.title}
                </h3>
                <p className="text-muted-foreground leading-relaxed">
                  {step.description}
                </p>
                
                {/* Decorative line */}
                {index < steps.length - 1 && (
                  <div className="hidden md:block absolute top-1/2 -right-4 w-8 h-px bg-gradient-to-r from-primary/30 to-transparent" />
                )}
              </GlassCard>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
