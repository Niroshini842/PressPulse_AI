'use client'

import { motion } from 'framer-motion'
import Link from 'next/link'
import { Instagram, Twitter } from 'lucide-react'

const cinematicEase = [0.16, 1, 0.3, 1]

const footerLinks = {
  product: [
    { label: 'Discover', href: '/discover' },
    { label: 'Collections', href: '/collections' },
    { label: 'How It Works', href: '/how-it-works' },
  ],
  support: [
    { label: 'Help Center', href: '/help' },
    { label: 'Contact', href: '/contact' },
    { label: 'FAQ', href: '/faq' },
  ],
  legal: [
    { label: 'Privacy', href: '/privacy' },
    { label: 'Terms', href: '/terms' },
    { label: 'Cookies', href: '/cookies' },
  ],
}

export function Footer() {
  return (
    <footer className="relative border-t border-glass-border bg-secondary/20">
      <div className="max-w-7xl mx-auto px-6 py-20">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-16">
          {/* Brand */}
          <div className="lg:col-span-2">
            <Link href="/" className="inline-block mb-8">
              <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary to-primary/80 flex items-center justify-center shadow-[0_0_20px_rgba(212,175,55,0.2)]">
                <span className="font-serif text-lg font-bold text-primary-foreground">L</span>
              </div>
              <div>
                <span className="font-serif text-xl tracking-[0.15em] text-foreground">LUXORA</span>
              </div>
              </div>
            </Link>
            <p className="text-muted-foreground leading-relaxed max-w-sm text-[15px]">
              Redefining personal style through artificial intelligence. 
              Discover fashion that speaks to your unique aesthetic.
            </p>
            
            {/* Social links */}
            <div className="flex items-center gap-5 mt-8">
              <motion.a
                href="#"
                whileHover={{ scale: 1.1, y: -2 }}
                whileTap={{ scale: 0.95 }}
                transition={{ duration: 0.5, ease: cinematicEase }}
                className="p-2 rounded-full bg-secondary border border-glass-border text-muted-foreground hover:text-foreground hover:border-primary/50 transition-all duration-500"
              >
                <Instagram className="w-5 h-5" />
              </motion.a>
              <motion.a
                href="#"
                whileHover={{ scale: 1.1, y: -2 }}
                whileTap={{ scale: 0.95 }}
                transition={{ duration: 0.5, ease: cinematicEase }}
                className="p-2 rounded-full bg-secondary border border-glass-border text-muted-foreground hover:text-foreground hover:border-primary/50 transition-all duration-500"
              >
                <Twitter className="w-5 h-5" />
              </motion.a>
            </div>
          </div>
          
          {/* Links */}
          <div>
            <h4 className="font-medium text-foreground mb-5 tracking-wide">Product</h4>
            <ul className="space-y-4">
              {footerLinks.product.map((link) => (
                <li key={link.label}>
                  <Link 
                    href={link.href}
                    className="text-sm text-muted-foreground hover:text-foreground transition-colors duration-700"
                  >
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
          
          <div>
            <h4 className="font-medium text-foreground mb-5 tracking-wide">Support</h4>
            <ul className="space-y-4">
              {footerLinks.support.map((link) => (
                <li key={link.label}>
                  <Link 
                    href={link.href}
                    className="text-sm text-muted-foreground hover:text-foreground transition-colors duration-700"
                  >
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
          
          <div>
            <h4 className="font-medium text-foreground mb-5 tracking-wide">Legal</h4>
            <ul className="space-y-4">
              {footerLinks.legal.map((link) => (
                <li key={link.label}>
                  <Link 
                    href={link.href}
                    className="text-sm text-muted-foreground hover:text-foreground transition-colors duration-700"
                  >
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </div>
        
        {/* Bottom bar */}
        <div className="mt-20 pt-10 border-t border-glass-border flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-sm text-muted-foreground tracking-wide">
            &copy; {new Date().getFullYear()} Luxora. All rights reserved.
          </p>
          <p className="text-sm text-muted-foreground">
            Crafted with precision in New York
          </p>
        </div>
      </div>
    </footer>
  )
}
