'use client'

import { motion } from 'framer-motion'
import { GlassCard } from './glass-card'
import { ExternalLink, Heart, ShoppingBag } from 'lucide-react'
import { useState } from 'react'
import { cn } from '@/lib/utils'

const cinematicEase = [0.16, 1, 0.3, 1]

export interface Recommendation {
  id: string
  name: string
  brand: string
  image: string
  category: string
  matchScore: number
}

interface RecommendationCardProps {
  recommendation: Recommendation
  index: number
}

export function RecommendationCard({ recommendation, index }: RecommendationCardProps) {
  const [isLiked, setIsLiked] = useState(false)
  const [isHovered, setIsHovered] = useState(false)
  
  return (
    <motion.div
      initial={{ opacity: 0, y: 60 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ 
        duration: 1.2, 
        delay: index * 0.15,
        ease: cinematicEase
      }}
      onHoverStart={() => setIsHovered(true)}
      onHoverEnd={() => setIsHovered(false)}
    >
      <GlassCard className="overflow-hidden group cursor-pointer">
        {/* Image container */}
        <div className="relative aspect-[3/4] overflow-hidden">
          <motion.img
            src={recommendation.image}
            alt={recommendation.name}
            className="w-full h-full object-cover"
            animate={{ scale: isHovered ? 1.05 : 1 }}
            transition={{ duration: 1, ease: cinematicEase }}
          />
          
          {/* Gradient overlay */}
          <div className="absolute inset-0 bg-gradient-to-t from-background via-transparent to-transparent opacity-60" />
          
          {/* Match score badge */}
          <div className="absolute top-4 left-4">
            <motion.div 
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.8, delay: index * 0.15 + 0.3, ease: cinematicEase }}
              className="px-3 py-1.5 rounded-full bg-background/80 backdrop-blur-sm border border-glass-border"
            >
              <span className="text-xs font-medium text-primary">
                {recommendation.matchScore}% Match
              </span>
            </motion.div>
          </div>
          
          {/* Category tag */}
          <div className="absolute top-4 right-4">
            <motion.div 
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.8, delay: index * 0.15 + 0.4, ease: cinematicEase }}
              className="px-3 py-1.5 rounded-full bg-primary/90 backdrop-blur-sm"
            >
              <span className="text-xs font-medium text-primary-foreground">
                {recommendation.category}
              </span>
            </motion.div>
          </div>
          
          {/* Hover actions */}
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: isHovered ? 1 : 0, y: isHovered ? 0 : 30 }}
            transition={{ duration: 0.6, ease: cinematicEase }}
            className="absolute bottom-4 left-4 right-4 flex gap-2"
          >
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => setIsLiked(!isLiked)}
              className={cn(
                "flex-1 flex items-center justify-center gap-2 py-3 rounded-xl backdrop-blur-sm border transition-all duration-500",
                isLiked 
                  ? "bg-primary/20 border-primary text-primary" 
                  : "bg-background/80 border-glass-border text-foreground hover:border-primary/50"
              )}
            >
              <Heart className={cn("w-4 h-4 transition-all duration-500", isLiked && "fill-current")} />
              <span className="text-sm font-medium">Save</span>
            </motion.button>
            
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              className="flex-1 flex items-center justify-center gap-2 py-3 rounded-xl bg-primary text-primary-foreground transition-all duration-500"
            >
              <ShoppingBag className="w-4 h-4" />
              <span className="text-sm font-medium">View</span>
            </motion.button>
          </motion.div>
        </div>
        
        {/* Content */}
        <div className="p-5">
          <div className="flex items-start justify-between gap-4">
            <div className="flex-1 min-w-0">
              <p className="text-xs text-primary font-medium tracking-wider uppercase mb-1">
                {recommendation.brand}
              </p>
              <h3 className="font-serif text-lg text-foreground truncate">
                {recommendation.name}
              </h3>
            </div>
            <motion.button
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.95 }}
              transition={{ duration: 0.4, ease: cinematicEase }}
              className="p-2 rounded-full bg-secondary border border-glass-border text-muted-foreground hover:text-foreground transition-colors duration-500"
            >
              <ExternalLink className="w-4 h-4" />
            </motion.button>
          </div>
          
          <div className="flex items-center justify-between mt-4 pt-4 border-t border-glass-border">
            <span className="text-sm text-muted-foreground">
              Style Match
            </span>
            <div className="flex items-center gap-1">
              {[...Array(5)].map((_, i) => (
                <motion.div
                  key={i}
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ duration: 0.5, delay: index * 0.1 + i * 0.1, ease: cinematicEase }}
                  className={cn(
                    "w-1.5 h-1.5 rounded-full transition-colors duration-500",
                    i < Math.floor(recommendation.matchScore / 20)
                      ? "bg-primary"
                      : "bg-muted"
                  )}
                />
              ))}
            </div>
          </div>
        </div>
      </GlassCard>
    </motion.div>
  )
}

interface RecommendationGridProps {
  recommendations: Recommendation[]
}

export function RecommendationGrid({ recommendations }: RecommendationGridProps) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
      {recommendations.map((rec, index) => (
        <RecommendationCard key={rec.id} recommendation={rec} index={index} />
      ))}
    </div>
  )
}
