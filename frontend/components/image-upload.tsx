'use client'

import { useState, useCallback, useRef, type DragEvent, type ChangeEvent } from 'react'
import { motion, AnimatePresence, useMotionValue, useSpring, useTransform } from 'framer-motion'
import { cn } from '@/lib/utils'
import { Upload, X, Sparkles, Image as ImageIcon, Check, Camera, Scan } from 'lucide-react'

interface ImageUploadProps {
  onImageSelect: (file: File) => void
  onClear: () => void
  previewUrl: string | null
  isAnalyzing?: boolean
}

const cinematicEase = [0.16, 1, 0.3, 1] as const

// Scanning line animation component
function ScanningOverlay() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.8, ease: cinematicEase }}
      className="absolute inset-0 z-20"
    >
      {/* Dark overlay with vignette */}
      <div className="absolute inset-0 bg-gradient-to-b from-background/60 via-background/40 to-background/60" />
      
      {/* Scanning line - slower, more elegant */}
      <motion.div
        initial={{ top: '0%' }}
        animate={{ top: '100%' }}
        transition={{
          duration: 3.5,
          repeat: Infinity,
          ease: 'linear',
        }}
        className="absolute left-0 right-0 h-[2px]"
      >
        <div className="absolute inset-0 bg-gradient-to-r from-transparent via-primary to-transparent" />
        <div className="absolute inset-0 bg-primary/50 blur-sm" />
        <div className="absolute inset-0 bg-primary/30 blur-md" />
      </motion.div>
      
      {/* Corner brackets - slower reveals */}
      <div className="absolute inset-4 pointer-events-none">
        {/* Top left */}
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.3, duration: 0.8, ease: cinematicEase }}
          className="absolute top-0 left-0 w-8 h-8 border-l-2 border-t-2 border-primary"
        />
        {/* Top right */}
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.45, duration: 0.8, ease: cinematicEase }}
          className="absolute top-0 right-0 w-8 h-8 border-r-2 border-t-2 border-primary"
        />
        {/* Bottom left */}
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.6, duration: 0.8, ease: cinematicEase }}
          className="absolute bottom-0 left-0 w-8 h-8 border-l-2 border-b-2 border-primary"
        />
        {/* Bottom right */}
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.75, duration: 0.8, ease: cinematicEase }}
          className="absolute bottom-0 right-0 w-8 h-8 border-r-2 border-b-2 border-primary"
        />
      </div>
      
      {/* Grid overlay */}
      <div className="absolute inset-0 opacity-20">
        <div 
          className="w-full h-full"
          style={{
            backgroundImage: 'linear-gradient(var(--primary) 1px, transparent 1px), linear-gradient(90deg, var(--primary) 1px, transparent 1px)',
            backgroundSize: '40px 40px',
          }}
        />
      </div>
      
      {/* Analysis info */}
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center p-8">
        <motion.div
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ delay: 0.3, duration: 1, ease: cinematicEase }}
          className="relative mb-6"
        >
          {/* Pulsing ring - slower, more elegant */}
          <motion.div
            animate={{ 
              scale: [1, 1.4, 1],
              opacity: [0.4, 0, 0.4],
            }}
            transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
            className="absolute inset-0 rounded-full bg-primary/30"
          />
          <div className="relative p-5 rounded-full bg-background/80 backdrop-blur-sm border border-primary/30">
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 6, repeat: Infinity, ease: 'linear' }}
            >
              <Scan className="w-8 h-8 text-primary" />
            </motion.div>
          </div>
        </motion.div>
        
        <motion.h3
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.5, duration: 0.8, ease: cinematicEase }}
          className="font-serif text-2xl text-foreground mb-2"
        >
          Analyzing Your Style
        </motion.h3>
        
        <motion.p
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.7, duration: 0.8, ease: cinematicEase }}
          className="text-muted-foreground text-sm max-w-xs"
        >
          Our AI is examining colors, patterns, and silhouettes
        </motion.p>
        
        {/* Analysis steps */}
        <motion.div
          initial={{ y: 30, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 1, duration: 0.8, ease: cinematicEase }}
          className="mt-8 space-y-3"
        >
          <AnalysisStep label="Detecting garments" delay={0} />
          <AnalysisStep label="Analyzing color palette" delay={1.2} />
          <AnalysisStep label="Matching style profile" delay={2.4} />
        </motion.div>
      </div>
    </motion.div>
  )
}

function AnalysisStep({ label, delay }: { label: string; delay: number }) {
  const [isComplete, setIsComplete] = useState(false)
  
  useState(() => {
    const timer = setTimeout(() => setIsComplete(true), (delay + 1) * 1000)
    return () => clearTimeout(timer)
  })
  
  return (
    <motion.div
      initial={{ x: -20, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      transition={{ delay: delay * 0.4, duration: 0.8, ease: cinematicEase }}
      className="flex items-center gap-3 text-sm"
    >
      <motion.div
        initial={{ scale: 0 }}
        animate={{ scale: isComplete ? 1 : 0.8 }}
        transition={{ duration: 0.6, ease: cinematicEase }}
        className={cn(
          'w-5 h-5 rounded-full flex items-center justify-center transition-colors duration-700',
          isComplete ? 'bg-primary' : 'bg-primary/20'
        )}
      >
        {isComplete ? (
          <Check className="w-3 h-3 text-primary-foreground" />
        ) : (
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
            className="w-2 h-2 border border-primary border-t-transparent rounded-full"
          />
        )}
      </motion.div>
      <span className={cn(
        'transition-colors duration-700',
        isComplete ? 'text-foreground' : 'text-muted-foreground'
      )}>
        {label}
      </span>
    </motion.div>
  )
}

// Floating particles for drag state - slower, more elegant
function FloatingParticles() {
  return (
    <div className="absolute inset-0 overflow-hidden pointer-events-none">
      {[...Array(8)].map((_, i) => (
        <motion.div
          key={i}
          initial={{ 
            opacity: 0,
            y: 100,
            x: Math.random() * 60 - 30,
          }}
          animate={{ 
            opacity: [0, 0.8, 0],
            y: -100,
            x: Math.random() * 60 - 30,
          }}
          transition={{
            duration: 4 + Math.random() * 2,
            repeat: Infinity,
            delay: Math.random() * 3,
            ease: 'easeOut',
          }}
          className="absolute"
          style={{
            left: `${15 + (i * 10)}%`,
            bottom: '20%',
          }}
        >
          <Sparkles className="w-4 h-4 text-primary/50" />
        </motion.div>
      ))}
    </div>
  )
}

export function ImageUpload({ 
  onImageSelect, 
  onClear, 
  previewUrl, 
  isAnalyzing = false 
}: ImageUploadProps) {
  const [isDragging, setIsDragging] = useState(false)
  const cardRef = useRef<HTMLDivElement>(null)
  
  // 3D tilt effect
  const x = useMotionValue(0)
  const y = useMotionValue(0)
  
  const springConfig = { damping: 30, stiffness: 100 }
  const rotateX = useSpring(useTransform(y, [-0.5, 0.5], [8, -8]), springConfig)
  const rotateY = useSpring(useTransform(x, [-0.5, 0.5], [-8, 8]), springConfig)
  
  const handleMouseMove = useCallback((e: React.MouseEvent<HTMLDivElement>) => {
    if (!cardRef.current) return
    
    const rect = cardRef.current.getBoundingClientRect()
    const centerX = rect.left + rect.width / 2
    const centerY = rect.top + rect.height / 2
    
    x.set((e.clientX - centerX) / rect.width)
    y.set((e.clientY - centerY) / rect.height)
  }, [x, y])
  
  const handleMouseLeave = useCallback(() => {
    x.set(0)
    y.set(0)
  }, [x, y])
  
  const handleDragEnter = useCallback((e: DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(true)
  }, [])
  
  const handleDragLeave = useCallback((e: DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(false)
  }, [])
  
  const handleDragOver = useCallback((e: DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
  }, [])
  
  const handleDrop = useCallback((e: DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(false)
    
    const files = e.dataTransfer.files
    if (files && files.length > 0) {
      const file = files[0]
      if (file.type.startsWith('image/')) {
        onImageSelect(file)
      }
    }
  }, [onImageSelect])
  
  const handleFileInput = useCallback((e: ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (files && files.length > 0) {
      onImageSelect(files[0])
    }
  }, [onImageSelect])
  
  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 1.2, delay: 0.3, ease: cinematicEase }}
      className="w-full max-w-2xl mx-auto perspective-1000"
    >
      <motion.div
        ref={cardRef}
        style={{
          rotateX,
          rotateY,
          transformStyle: 'preserve-3d',
        }}
        onMouseMove={handleMouseMove}
        onMouseLeave={handleMouseLeave}
        className="relative"
      >
        <AnimatePresence mode="wait">
          {previewUrl ? (
            <motion.div
              key="preview"
              initial={{ opacity: 0, scale: 0.95, rotateY: -5 }}
              animate={{ opacity: 1, scale: 1, rotateY: 0 }}
              exit={{ opacity: 0, scale: 0.95, rotateY: 5 }}
              transition={{ duration: 1, ease: cinematicEase }}
              className="relative aspect-[4/5] max-h-[600px] rounded-3xl overflow-hidden"
            >
              {/* Card background with glass effect */}
              <div className="absolute inset-0 bg-gradient-to-br from-secondary/80 via-secondary/60 to-secondary/80 backdrop-blur-xl" />
              
              {/* Image container */}
              <div className="absolute inset-3 rounded-2xl overflow-hidden">
                <motion.img
                  initial={{ scale: 1.08 }}
                  animate={{ scale: 1 }}
                  transition={{ duration: 1.4, ease: cinematicEase }}
                  src={previewUrl}
                  alt="Selected fashion item"
                  className="w-full h-full object-cover"
                />
                
                {/* Subtle gradient overlay */}
                <div className="absolute inset-0 bg-gradient-to-t from-background/40 via-transparent to-transparent" />
              </div>
              
              {/* Analyzing overlay */}
              <AnimatePresence>
                {isAnalyzing && <ScanningOverlay />}
              </AnimatePresence>
              
              {/* Success state badge */}
              <AnimatePresence>
                {!isAnalyzing && (
                  <motion.div
                    initial={{ opacity: 0, y: 30 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -30 }}
                    transition={{ delay: 0.5, duration: 0.8, ease: cinematicEase }}
                    className="absolute bottom-6 left-6 right-6"
                  >
                    <div className="flex items-center gap-3 px-5 py-4 rounded-2xl bg-background/80 backdrop-blur-md border border-glass-border">
                      <div className="p-2 rounded-full bg-primary/10">
                        <Check className="w-5 h-5 text-primary" />
                      </div>
                      <div className="flex-1">
                        <p className="text-sm font-medium text-foreground">Style Analyzed</p>
                        <p className="text-xs text-muted-foreground">Ready for recommendations</p>
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
              
              {/* Clear button */}
              {!isAnalyzing && (
                <motion.button
                  onClick={onClear}
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  whileHover={{ scale: 1.08 }}
                  whileTap={{ scale: 0.95 }}
                  transition={{ duration: 0.5, ease: cinematicEase }}
                  className="absolute top-5 right-5 p-3 rounded-full bg-background/80 backdrop-blur-md border border-glass-border text-foreground hover:text-primary hover:border-primary/50 transition-colors duration-500 z-30"
                >
                  <X className="w-5 h-5" />
                </motion.button>
              )}
              
              {/* Premium edge effects */}
              <div className="absolute inset-0 rounded-3xl pointer-events-none">
                {/* Top shine */}
                <div className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-foreground/20 to-transparent" />
                {/* Inner shadow */}
                <div className="absolute inset-0 rounded-3xl shadow-inner" />
              </div>
              
              {/* Outer glow */}
              <div className="absolute -inset-px rounded-3xl bg-gradient-to-br from-primary/20 via-transparent to-primary/10 opacity-0 group-hover:opacity-100 transition-opacity -z-10" />
            </motion.div>
          ) : (
            <motion.div
              key="upload"
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              transition={{ duration: 1, ease: cinematicEase }}
              onDragEnter={handleDragEnter}
              onDragLeave={handleDragLeave}
              onDragOver={handleDragOver}
              onDrop={handleDrop}
              className={cn(
                'relative aspect-[4/5] max-h-[600px] rounded-3xl overflow-hidden cursor-pointer group transition-all duration-700',
                isDragging && 'scale-[1.02]'
              )}
            >
              {/* Background layers */}
              <div className={cn(
                'absolute inset-0 transition-all duration-700',
                isDragging 
                  ? 'bg-gradient-to-br from-primary/10 via-primary/5 to-primary/10' 
                  : 'bg-gradient-to-br from-secondary/80 via-secondary/60 to-secondary/80'
              )} />
              
              {/* Animated border */}
              <div className={cn(
                'absolute inset-0 rounded-3xl transition-all duration-700',
                isDragging
                  ? 'border-2 border-primary shadow-[0_0_50px_rgba(212,175,55,0.15)]'
                  : 'border border-glass-border group-hover:border-primary/30'
              )} />
              
              {/* Floating particles when dragging */}
              <AnimatePresence>
                {isDragging && <FloatingParticles />}
              </AnimatePresence>
              
              {/* Inner dashed border */}
              <div className={cn(
                'absolute inset-4 rounded-2xl border-2 border-dashed transition-all duration-700',
                isDragging 
                  ? 'border-primary/50' 
                  : 'border-glass-border group-hover:border-foreground/20'
              )} />
              
              {/* Hidden file input */}
              <input
                type="file"
                accept="image/*"
                onChange={handleFileInput}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
              />
              
              {/* Content */}
              <div className="absolute inset-0 flex flex-col items-center justify-center p-8 text-center">
                {/* Icon container */}
                <motion.div
                  animate={isDragging 
                    ? { scale: 1.12, y: -8 } 
                    : { scale: 1, y: 0 }
                  }
                  transition={{ duration: 0.6, ease: cinematicEase }}
                  className="mb-8 relative"
                >
                  {/* Background glow */}
                  <motion.div
                    animate={isDragging 
                      ? { scale: 1.5, opacity: 0.5 } 
                      : { scale: 1, opacity: 0.15 }
                    }
                    transition={{ duration: 0.8, ease: cinematicEase }}
                    className="absolute inset-0 bg-primary rounded-full blur-2xl"
                  />
                  
                  {/* Icon ring */}
                  <div className={cn(
                    'relative p-8 rounded-full border-2 transition-all duration-700',
                    isDragging 
                      ? 'bg-primary/20 border-primary' 
                      : 'bg-secondary border-glass-border group-hover:border-primary/30 group-hover:bg-primary/5'
                  )}>
                    <AnimatePresence mode="wait">
                      {isDragging ? (
                        <motion.div
                          key="drop"
                          initial={{ scale: 0, rotate: -90 }}
                          animate={{ scale: 1, rotate: 0 }}
                          exit={{ scale: 0, rotate: 90 }}
                          transition={{ duration: 0.5, ease: cinematicEase }}
                        >
                          <ImageIcon className="w-12 h-12 text-primary" />
                        </motion.div>
                      ) : (
                        <motion.div
                          key="upload"
                          initial={{ scale: 0 }}
                          animate={{ scale: 1 }}
                          exit={{ scale: 0 }}
                          transition={{ duration: 0.5, ease: cinematicEase }}
                        >
                          <Upload className="w-12 h-12 text-muted-foreground group-hover:text-primary transition-colors duration-500" />
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>
                </motion.div>
                
                {/* Text content */}
                <motion.div
                  animate={isDragging ? { y: -4 } : { y: 0 }}
                  transition={{ duration: 0.6, ease: cinematicEase }}
                >
                  <h3 className={cn(
                    'font-serif text-2xl md:text-3xl mb-3 transition-colors duration-700',
                    isDragging ? 'text-primary' : 'text-foreground'
                  )}>
                    {isDragging ? 'Drop Your Image' : 'Upload Your Look'}
                  </h3>
                  
                  <p className="text-muted-foreground max-w-sm leading-relaxed mb-8">
                    {isDragging 
                      ? 'Release to begin style analysis'
                      : 'Drag and drop an image, or click to browse. Our AI will analyze your style and curate personalized recommendations.'
                    }
                  </p>
                </motion.div>
                
                {/* File type badges */}
                <motion.div
                  animate={isDragging ? { opacity: 0, y: 10 } : { opacity: 1, y: 0 }}
                  className="flex items-center gap-3"
                >
                  {['JPG', 'PNG', 'WebP', 'HEIC'].map((format, i) => (
                    <motion.span
                      key={format}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.1 * i }}
                      className="px-4 py-2 rounded-full bg-secondary/80 border border-glass-border text-xs text-muted-foreground font-medium"
                    >
                      {format}
                    </motion.span>
                  ))}
                </motion.div>
                
                {/* Camera button for mobile */}
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: 0.5 }}
                  className="mt-8 md:hidden"
                >
                  <button className="inline-flex items-center gap-2 px-6 py-3 rounded-full bg-primary/10 border border-primary/20 text-primary text-sm font-medium">
                    <Camera className="w-4 h-4" />
                    Take Photo
                  </button>
                </motion.div>
              </div>
              
              {/* Premium edge effects */}
              <div className="absolute inset-0 rounded-3xl pointer-events-none">
                {/* Top shine */}
                <div className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-foreground/10 to-transparent" />
              </div>
            </motion.div>
          )}
        </AnimatePresence>
        
        {/* Shadow layer */}
        <div 
          className="absolute -inset-4 rounded-3xl bg-primary/5 blur-3xl -z-10 opacity-0 group-hover:opacity-100 transition-opacity duration-500"
          style={{ transform: 'translateZ(-50px)' }}
        />
      </motion.div>
    </motion.div>
  )
}
