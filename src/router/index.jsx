import React, { useState, useEffect, useCallback, useContext } from 'react';
import { RouterContext } from './context';

export function BrowserRouter({ children }) {
  const [pathname, setPathname] = useState(() => {
    if (typeof window !== 'undefined') {
      const p = window.location.pathname;
      return p.length > 1 && p.endsWith('/') ? p.slice(0, -1) : (p || '/');
    }
    return '/';
  });

  useEffect(() => {
    const handlePopState = () => {
      const p = window.location.pathname;
      setPathname(p.length > 1 && p.endsWith('/') ? p.slice(0, -1) : (p || '/'));
    };
    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, []);

  const navigate = useCallback((to) => {
    if (typeof window !== 'undefined') {
      const p = to.length > 1 && to.endsWith('/') ? to.slice(0, -1) : (to || '/');
      if (p !== pathname) {
        window.history.pushState({}, '', to);
        setPathname(p);
      }
    }
  }, [pathname]);

  return (
    <RouterContext.Provider value={{ pathname, navigate }}>
      {children}
    </RouterContext.Provider>
  );
}

export function NavLink({ to, className, children, onClick, ...props }) {
  const { pathname, navigate } = useContext(RouterContext);
  const isActive = pathname === to || (to !== '/' && pathname.startsWith(to));

  const handleClick = (e) => {
    e.preventDefault();
    if (onClick) onClick(e);
    navigate(to);
  };

  const resolvedClassName = typeof className === 'function'
    ? className({ isActive })
    : `${className || ''} ${isActive ? 'active' : ''}`.trim();

  return (
    <a href={to} onClick={handleClick} className={resolvedClassName} {...props}>
      {children}
    </a>
  );
}

export function Routes({ children }) {
  const { pathname } = useContext(RouterContext);
  let match = null;

  React.Children.forEach(children, (child) => {
    if (!match && React.isValidElement(child)) {
      const { path } = child.props;
      if (path === pathname) {
        match = child;
      }
    }
  });

  // Default fallback if no route matches
  if (!match) {
    React.Children.forEach(children, (child) => {
      if (!match && React.isValidElement(child) && child.props.path === '/') {
        match = child;
      }
    });
  }

  return match;
}

export function Route({ element }) {
  return element;
}
