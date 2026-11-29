import { useEffect, useRef } from 'react'
import { auth } from '../../lib/firebase.js'

// Saves and account actions belong to this mounted Profile and Firebase identity.
export function useProfileOperation(firebaseUser) {
  const mounted = useRef(false)
  const active = useRef(null)
  useEffect(() => {
    mounted.current = true
    return () => { mounted.current = false; active.current = null }
  }, [])
  function begin() {
    if (!mounted.current || active.current || !firebaseUser?.uid
      || auth.currentUser?.uid !== firebaseUser.uid) return null
    const request = { uid: firebaseUser.uid }
    active.current = request
    return request
  }
  function isCurrent(request) {
    return mounted.current && active.current === request && auth.currentUser?.uid === request.uid
  }
  function end(request) {
    if (active.current === request) active.current = null
  }
  return { begin, isCurrent, end }
}
