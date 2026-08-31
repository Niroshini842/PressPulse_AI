'use client'

import { motion, useScroll, useTransform } from 'framer-motion'
import Link from 'next/link'
import { useState, useEffect } from 'react'
import { cn } from '@/lib/utils'
import { Menu, X } from 'lucide-react'

const cinematicEase = [0.16, 1, 0.3, 1]

const navItems = [
  { label: 'Discover', href: '/discover' },
  { label: 'Collections', href: '/collections' },
  { label: 'How It Works', href: '/how-it-works' },
]

export function Navigation() {
  const [isOpen, setIsOpen] = useState(false)
  const [isScrolled, setIsScrolled] = useState(false)
  
  const { scrollY } = useScroll()
  const headerOpacity = useTransform(scrollY, [0, 100], [0, 1])
  
  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 50)
    }
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])
  
  return (
    <>
      <motion.header
        className={cn(
          'fixed top-0 left-0 right-0 z-50 transition-all duration-700',
          isScrolled ? 'py-4' : 'py-6'
        )}
      >
        {/* Background blur */}
        <motion.div 
          style={{ opacity: headerOpacity }}
          className="absolute inset-0 bg-background/80 backdrop-blur-xl border-b border-glass-border"
        />
        
        <nav className="relative max-w-7xl mx-auto px-6">
          <div className="flex items-center justify-between">
            {/* Logo */}
            <Link href="/" className="relative z-10">
              <motion.div
                whileHover={{ scale: 1.02 }}
                transition={{ duration: 0.5, ease: cinematicEase }}
                className="flex items-center gap-3"
              >
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary to-primary/80 flex items-center justify-center shadow-[0_0_20px_rgba(212,175,55,0.2)]">
                  <span className="font-serif text-lg font-bold text-primary-foreground">L</span>
                </div>
                <div className="hidden sm:block">
                  <span className="font-serif text-xl tracking-[0.15em] text-foreground">LUXORA</span>
                </div>
              </motion.div>
            </Link>
            
            {/* Desktop Navigation - Center */}
            <div className="hidden md:flex items-center gap-10 absolute left-1/2 -translate-x-1/2">
              {navItems.map((item) => (
                <Link 
                  key={item.label} 
                  href={item.href}
                  className="text-sm text-muted-foreground hover:text-foreground transition-colors duration-700 relative group tracking-wide"
                >
                  {item.label}
                  <span className="absolute -bottom-1.5 left-0 w-0 h-px bg-primary transition-all duration-700 ease-out group-hover:w-full" />
                </Link>
              ))}
            </div>
            
            {/* CTA Button */}
            <div className="hidden md:block">
              <Link href="/discover">
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  transition={{ duration: 0.6, ease: cinematicEase }}
                  className="px-7 py-2.5 rounded-full bg-primary text-primary-foreground text-sm font-medium tracking-wide hover:shadow-[0_0_40px_rgba(212,175,55,0.3)] transition-all duration-700"
                >
                  Get Started
                </motion.button>
              </Link>
            </div>
            
            {/* Mobile Menu Button */}
            <motion.button
              whileTap={{ scale: 0.95 }}
              transition={{ duration: 0.3 }}
              onClick={() => setIsOpen(!isOpen)}
              className="md:hidden relative z-10 p-2 text-foreground"
            >
              {isOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </motion.button>
          </div>
        </nav>
      </motion.header>
      
      {/* Mobile Menu */}
      <motion.div
        initial={false}
        animate={isOpen ? { opacity: 1, x: 0 } : { opacity: 0, x: '100%' }}
        transition={{ duration: 0.6, ease: cinematicEase }}
        className="fixed inset-0 z-40 md:hidden"
      >
        <div className="absolute inset-0 bg-background/98 backdrop-blur-xl" />
        <nav className="relative h-full flex flex-col items-center justify-center gap-8">
          {navItems.map((item, index) => (
            <motion.div
              key={item.label}
              initial={{ opacity: 0, y: 30 }}
              animate={isOpen ? { opacity: 1, y: 0 } : { opacity: 0, y: 30 }}
              transition={{ delay: index * 0.12, duration: 0.8, ease: cinematicEase }}
            >
              <Link 
                href={item.href}
                onClick={() => setIsOpen(false)}
                className="font-serif text-3xl text-foreground hover:text-primary transition-colors duration-500"
              >
                {item.label}
              </Link>
            </motion.div>
          ))}
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={isOpen ? { opacity: 1, y: 0 } : { opacity: 0, y: 30 }}
            transition={{ delay: 0.5, duration: 0.8, ease: cinematicEase }}
          >
            <Link href="/discover" onClick={() => setIsOpen(false)}>
              <button className="mt-8 px-8 py-3 rounded-full bg-primary text-primary-foreground font-medium">
                Get Started
              </button>
            </Link>
          </motion.div>
        </nav>
      </motion.div>
    </>
  )
}
