import {
  CircleDollarSign,
  Goal,
  LayoutDashboard,
  Settings,
  UsersRound,
} from 'lucide-react'
import { matchPath } from 'react-router-dom'

export const adminWorkspaceNavGroups = [
  {
    id: 'overview',
    icon: LayoutDashboard,
    label: 'Overview',
    items: [
      {
        label: 'Review Cases',
        to: '/admin/review-cases',
        end: true,
      },
    ],
  },
  {
    id: 'people',
    icon: UsersRound,
    label: 'People',
    items: [
      {
        label: 'User Directory',
        to: '/admin/users',
        end: true,
      },
    ],
  },
  {
    id: 'games',
    icon: Goal,
    label: 'Games',
    items: [
      {
        label: 'Community Games',
        to: '/admin/community-games',
        end: true,
      },
      {
        label: 'Need a Sub',
        to: '/admin/need-a-sub',
        end: true,
      },
      {
        label: 'Official Games',
        to: '/admin/official-games',
        end: true,
      },
      {
        label: 'Create Official Game',
        to: '/admin/official-games/new',
        end: true,
      },
    ],
  },
  {
    id: 'money',
    icon: CircleDollarSign,
    label: 'Money',
    items: [
      {
        label: 'Money Issues',
        to: '/admin/money/issues',
        end: true,
      },
      {
        label: 'User Money',
        to: '/admin/money/users',
        end: true,
      },
      {
        label: 'Payments',
        to: '/admin/money/payments',
        end: true,
      },
      {
        label: 'Refunds',
        to: '/admin/money/refunds',
        end: true,
      },
      {
        label: 'Credits',
        to: '/admin/money/credits',
        end: true,
      },
    ],
  },
  {
    id: 'system',
    icon: Settings,
    label: 'System',
    items: [
      {
        label: 'Notification Lookup',
        to: '/admin/notifications',
        end: true,
      },
      {
        label: 'Admin Action Log',
        to: '/admin/audit',
        end: true,
      },
      {
        label: 'Platform Notices',
        to: '/admin/platform-notices',
        end: true,
      },
    ],
  },
]

export const adminWorkspaceNavItems = adminWorkspaceNavGroups.flatMap(
  (group) => group.items,
)

export function hasAdminWorkspaceAccess(adminAccess) {
  return adminAccess?.role === 'admin' && adminAccess?.account_status === 'active'
}

export function canAccessAdminWorkspaceItem(item, adminAccess) {
  return Boolean(item) && hasAdminWorkspaceAccess(adminAccess)
}

export function getVisibleAdminWorkspaceNavItems(adminAccess) {
  return hasAdminWorkspaceAccess(adminAccess) ? adminWorkspaceNavItems : []
}

export function getVisibleAdminWorkspaceNavGroups(adminAccess) {
  return adminWorkspaceNavGroups
    .map((group) => ({
      ...group,
      items: group.items.filter((item) =>
        canAccessAdminWorkspaceItem(item, adminAccess),
      ),
    }))
    .filter((group) => group.items.length > 0)
}

export function getDefaultAdminPath(adminAccess) {
  return getVisibleAdminWorkspaceNavItems(adminAccess)[0]?.to || '/admin/sign-in'
}

export function isAdminWorkspaceItemActive(item, pathname) {
  if (item.to === '/admin/users') {
    return pathname === item.to || pathname.startsWith('/admin/users/')
  }

  if (item.to === '/admin/review-cases') {
    return pathname === item.to || pathname.startsWith('/admin/review-cases/')
  }

  if (item.to === '/admin/community-games') {
    return pathname === item.to || pathname.startsWith('/admin/community-games/')
  }

  if (item.to === '/admin/need-a-sub') {
    return pathname === item.to || pathname.startsWith('/admin/need-a-sub/')
  }

  if (item.to === '/admin/notifications') {
    return pathname === item.to || pathname.startsWith('/admin/notifications/')
  }

  if (item.to === '/admin/platform-notices') {
    return pathname === item.to || pathname.startsWith('/admin/platform-notices/')
  }

  if (item.to === '/admin/official-games') {
    return (
      pathname === item.to
      || (pathname.startsWith('/admin/official-games/') && pathname !== '/admin/official-games/new')
    )
  }

  if (item.to === '/admin/money/issues') {
    return pathname === item.to || pathname.startsWith('/admin/money/issues/')
  }

  if (item.to === '/admin/money/payments') {
    return pathname === item.to || pathname.startsWith('/admin/money/payments/')
  }

  if (item.to === '/admin/money/refunds') {
    return pathname === item.to || pathname.startsWith('/admin/money/refunds/')
  }

  if (item.to === '/admin/money/credits') {
    return pathname === item.to || pathname.startsWith('/admin/money/credits/')
  }

  if (item.to === '/admin/money/users') {
    return pathname === item.to || pathname.startsWith('/admin/money/users/')
  }

  return pathname === item.to
}

// Every admin address registered in routes/AppRoutes.jsx, including detail
// pages that have no navigation item. Keep this list in step with those routes.
const adminPagePaths = [
  '/admin',
  '/admin/audit',
  '/admin/review-cases',
  '/admin/review-cases/:reviewCaseId',
  '/admin/users',
  '/admin/staff',
  '/admin/users/:userId',
  '/admin/users/:userId/game-activity',
  '/admin/users/:userId/need-a-sub-activity',
  '/admin/community-games',
  '/admin/community-games/:gameId',
  '/admin/need-a-sub',
  '/admin/need-a-sub/requests/:requestId',
  '/admin/need-a-sub/:postId',
  '/admin/notifications',
  '/admin/notifications/:notificationId',
  '/admin/platform-notices',
  '/admin/platform-notices/new',
  '/admin/platform-notices/:noticeId',
  '/admin/money/payments',
  '/admin/money/payments/:paymentId',
  '/admin/money/users',
  '/admin/money/users/:userId',
  '/admin/money/credits',
  '/admin/money/credits/:creditId',
  '/admin/money/issues',
  '/admin/money/issues/:moneyIssueId',
  '/admin/money/financial-outcomes/:financialOutcomeId',
  '/admin/money/refunds',
  '/admin/money/refunds/:refundId',
  '/admin/official-games',
  '/admin/official-games/new',
  '/admin/official-games/:gameId/edit',
  '/admin/official-games/:gameId',
]

// Every active admin may open every admin page, so a real admin page is one
// the account can open.
export function canAccessAdminPath(pathname, adminAccess) {
  if (!hasAdminWorkspaceAccess(adminAccess)) {
    return false
  }

  return adminPagePaths.some((path) => matchPath({ path, end: true }, pathname))
}
