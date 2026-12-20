export const ROUTES = {
  HOME: '/',
  AUTH: '/auth',
  PLAY: '/play',
  GAME: '/games/:gameId',
  LOCAL: '/local',
  PROFILE: '/profile',
  MODERATION: '/moderation',
}

export const ADMIN_ROLE = 'ADMIN'

export function gameRoomPath(gameId) {
  return `/games/${gameId}`
}

export function buildNavigationLinks(user, isGuest) {
  if (!user && !isGuest) {
    return []
  }

  const links = [{ path: ROUTES.HOME, label: 'Dashboard' }]

  if (user) {
    links.push({ path: ROUTES.PLAY, label: 'Play' })
  }

  links.push({ path: ROUTES.LOCAL, label: 'Local 2P' })

  if (user) {
    links.push({ path: ROUTES.PROFILE, label: 'Profile' })
    links.push({
      path: ROUTES.MODERATION,
      label: user.role === ADMIN_ROLE ? 'Moderation' : 'Reports',
    })
  }

  return links
}
