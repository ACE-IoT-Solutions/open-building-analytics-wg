import { onMounted, onUnmounted, ref } from "vue";

export function parseRoute(hash: string): { page: string; id: string } {
  const [page = "rules", ...rest] = hash.replace(/^#\/?/, "").split("/");
  return { page: page || "rules", id: rest.join("/") };
}
export function useRoute() {
  const route = ref(parseRoute(window.location.hash));
  const update = () => {
    route.value = parseRoute(window.location.hash);
  };
  onMounted(() => window.addEventListener("hashchange", update));
  onUnmounted(() => window.removeEventListener("hashchange", update));
  return route;
}
