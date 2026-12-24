// The card a relation, a change or a tool's answer names: the one of that
// repository when two hold the key, else the one that has it.
export function findCard(byKey, repository, key) {
  return byKey.get(`${repository}:${key}`) ?? byKey.get(key);
}
