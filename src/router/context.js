import { createContext, useContext } from 'react';

export const RouterContext = createContext({
  pathname: '/',
  navigate: () => {}
});

export function useLocation() {
  const { pathname } = useContext(RouterContext);
  return { pathname };
}

export function useNavigate() {
  const { navigate } = useContext(RouterContext);
  return navigate;
}
