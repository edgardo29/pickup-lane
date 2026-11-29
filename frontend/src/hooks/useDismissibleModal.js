import { useEffect, useLayoutEffect, useRef } from 'react'

let bodyLockCount = 0
let unlockedOverflow = ''

export function useModalBodyLock() {
  useEffect(() => {
    if (bodyLockCount === 0) unlockedOverflow = document.body.style.overflow
    bodyLockCount += 1
    document.body.style.overflow = 'hidden'

    return () => {
      bodyLockCount -= 1
      if (bodyLockCount === 0) document.body.style.overflow = unlockedOverflow
    }
  }, [])
}

export function useDismissibleModal(onDismiss) {
  useModalBodyLock()

  useEffect(() => {
    const handleKeyDown = (event) => {
      if (event.key === 'Escape') {
        onDismiss()
      }
    }

    document.addEventListener('keydown', handleKeyDown)

    return () => document.removeEventListener('keydown', handleKeyDown)
  }, [onDismiss])
}

export function dismissOnBackdropMouseDown(event, onDismiss) {
  if (event.target === event.currentTarget) {
    onDismiss()
  }
}


// Opt-in keyboard and focus behavior shared by Profile and identity confirmation.
export function useAccessibleModal(onDismiss) {
  const ref = useRef(null)
  const dismiss = useRef(onDismiss)
  useEffect(() => { dismiss.current = onDismiss }, [onDismiss])
  useModalBodyLock()
  useLayoutEffect(() => {
    const dialog = ref.current
    const opener = document.activeElement
    const isTop = () => [...document.querySelectorAll('[role="dialog"]')].at(-1) === dialog
    const controls = () => [...dialog.querySelectorAll('*')].filter((element) =>
      element.matches('button:not(:disabled), input:not(:disabled):not([type="hidden"]), select:not(:disabled), textarea:not(:disabled), a[href], [tabindex="0"]')
      && !element.closest('[hidden], [inert]'))
    const focusFirst = () => (controls()[0] || dialog).focus()
    focusFirst()
    function keepFocus(event) {
      if (isTop() && !dialog.contains(event.target)) focusFirst()
    }
    function handleKey(event) {
      if (!isTop()) return
      if (event.key === 'Escape') {
        event.preventDefault()
        event.stopImmediatePropagation()
        dismiss.current()
      } else if (event.key === 'Tab') {
        const elements = controls()
        const first = elements[0], last = elements.at(-1)
        if (!first) { event.preventDefault(); dialog.focus() }
        else if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus() }
        else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus() }
      }
    }
    document.addEventListener('focusin', keepFocus)
    document.addEventListener('keydown', handleKey, true)
    return () => {
      document.removeEventListener('focusin', keepFocus)
      document.removeEventListener('keydown', handleKey, true)
      if (opener?.isConnected) {
        opener.focus()
        // Confirmation can close before the action re-enables its opener.
        if (document.activeElement !== opener) {
          const parent = opener.closest('[role="dialog"]')
          const control = parent?.querySelector('button:not(:disabled), input:not(:disabled)')
          const target = control || parent
          if (target === parent && parent && !parent.hasAttribute('tabindex')) parent.tabIndex = -1
          target?.focus()
        }
      }
    }
  }, [])
  return ref
}
