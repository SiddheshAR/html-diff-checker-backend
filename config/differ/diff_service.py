from bs4 import BeautifulSoup
import hashlib
from difflib import SequenceMatcher
from typing import Dict, List, Tuple, Set, Optional
import re


class ImprovedHTMLDiffer:
    """
    Advanced HTML diffing with multiple matching strategies:
    1. ID-based matching (most reliable)
    2. Structural fingerprint matching
    3. Content-based fuzzy matching
    4. Tree position matching
    """
    
    def __init__(self, min_similarity: float = 0.6):
        self.min_similarity = min_similarity
        self.ignore_tags = {'script', 'style', 'noscript', 'meta', 'link', 'head'}
        
    def compare(self, old_html: str, new_html: str) -> Dict:
        """Main comparison method"""
        old_soup = BeautifulSoup(old_html, 'html.parser')
        new_soup = BeautifulSoup(new_html, 'html.parser')
        
        # Extract and enrich elements
        old_elements = self._extract_elements(old_soup)
        new_elements = self._extract_elements(new_soup)
        
        # Multi-pass matching
        matched, added, removed = self._multi_pass_matching(old_elements, new_elements)
        
        # Analyze modifications
        modified = self._find_modifications(matched)
        
        # Generate comprehensive report
        return self._generate_report(matched, added, removed, modified)
    
    def _extract_elements(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract elements with comprehensive metadata"""
        elements = []
        
        for idx, elem in enumerate(soup.find_all(True)):
            if elem.name in self.ignore_tags:
                continue
            
            # Get various text representations
            direct_text = self._get_direct_text(elem)
            full_text = self._get_full_text(elem)
            
            # Skip empty non-structural elements
            if not full_text and elem.name not in {'html', 'body', 'div', 'section', 
                                                    'article', 'header', 'footer', 'nav',
                                                    'main', 'aside', 'ul', 'ol', 'table'}:
                continue
            
            element_data = {
                'index': idx,
                'tag': elem.name,
                'id': elem.get('id', ''),
                'classes': elem.get('class', []),
                'attrs': self._clean_attrs(elem.attrs),
                'direct_text': direct_text,
                'full_text': full_text,
                'html': str(elem)[:500],  # Limited HTML for debugging
                
                # Structural properties
                'depth': self._get_depth(elem),
                'position': self._get_position(elem),
                'child_count': len(list(elem.children)),
                'path': self._get_path(elem),
                
                # Fingerprints for matching
                'id_fingerprint': self._id_fingerprint(elem),
                'structural_fingerprint': self._structural_fingerprint(elem),
                'content_fingerprint': self._content_fingerprint(elem),
                'semantic_fingerprint': self._semantic_fingerprint(elem),
            }
            
            elements.append(element_data)
        
        return elements
    
    def _get_direct_text(self, elem) -> str:
        """Get text directly in element (not from descendants)"""
        texts = []
        for child in elem.children:
            if isinstance(child, str):
                text = child.strip()
                if text:
                    texts.append(text)
        return ' '.join(texts)
    
    def _get_full_text(self, elem) -> str:
        """Get all text content including descendants"""
        text = elem.get_text(separator=' ', strip=True)
        # Normalize whitespace
        return re.sub(r'\s+', ' ', text)
    
    def _clean_attrs(self, attrs) -> Dict:
        """Clean attributes, removing noise"""
        if not attrs:
            return {}
        
        cleaned = dict(attrs)
        # Remove dynamic/unstable attributes
        noise_attrs = ['data-reactid', 'data-react-checksum', 'style']
        for attr in noise_attrs:
            cleaned.pop(attr, None)
        
        return cleaned
    
    def _get_depth(self, elem) -> int:
        """Calculate depth in DOM tree"""
        depth = 0
        current = elem.parent
        while current and current.name:
            depth += 1
            current = current.parent
        return depth
    
    def _get_position(self, elem) -> int:
        """Get position among siblings"""
        if not elem.parent:
            return 0
        siblings = [s for s in elem.parent.children if hasattr(s, 'name')]
        try:
            return siblings.index(elem)
        except (ValueError, AttributeError):
            return 0
    
    def _get_path(self, elem) -> str:
        """Get CSS-like path to element"""
        path_parts = []
        current = elem
        
        while current and current.name:
            part = current.name
            if current.get('id'):
                part += f"#{current.get('id')}"
            elif current.get('class'):
                classes = '.'.join(current.get('class', [])[:2])  # Limit to 2 classes
                part += f".{classes}"
            
            path_parts.insert(0, part)
            current = current.parent
            
            # Limit path length
            if len(path_parts) >= 5:
                break
        
        return ' > '.join(path_parts)
    
    def _id_fingerprint(self, elem) -> str:
        """Fingerprint based on ID (most stable)"""
        elem_id = elem.get('id', '')
        if elem_id:
            return f"id:{elem_id}"
        return ""
    
    def _structural_fingerprint(self, elem) -> str:
        """Fingerprint based on structure"""
        parts = [
            elem.name,
            ''.join(sorted(elem.get('class', []))),
            str(len(list(elem.children))),
            elem.parent.name if elem.parent and elem.parent.name else '',
        ]
        return hashlib.md5('|'.join(parts).encode()).hexdigest()
    
    def _content_fingerprint(self, elem) -> str:
        """Fingerprint based on content"""
        text = self._get_full_text(elem)[:200]  # Limit length
        normalized = re.sub(r'\s+', ' ', text.lower())
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def _semantic_fingerprint(self, elem) -> str:
        """Fingerprint combining structure and semantics"""
        parts = [
            elem.name,
            elem.get('id', ''),
            ''.join(sorted(elem.get('class', []))),
            elem.get('role', ''),
            elem.get('aria-label', ''),
        ]
        return hashlib.md5('|'.join(parts).encode()).hexdigest()
    
    def _multi_pass_matching(self, old_elems: List[Dict], new_elems: List[Dict]) -> Tuple:
        """Multi-pass element matching with different strategies"""
        matched = []
        used_old = set()
        used_new = set()
        
        # PASS 1: Match by ID (most reliable)
        for old_elem in old_elems:
            if old_elem['id']:
                for new_elem in new_elems:
                    if (new_elem['id'] == old_elem['id'] and 
                        id(new_elem) not in used_new):
                        matched.append((old_elem, new_elem))
                        used_old.add(id(old_elem))
                        used_new.add(id(new_elem))
                        break
        
        # PASS 2: Match by semantic fingerprint (classes + role + aria)
        for old_elem in old_elems:
            if id(old_elem) in used_old:
                continue
                
            for new_elem in new_elems:
                if (id(new_elem) not in used_new and
                    old_elem['semantic_fingerprint'] == new_elem['semantic_fingerprint'] and
                    old_elem['tag'] == new_elem['tag']):
                    matched.append((old_elem, new_elem))
                    used_old.add(id(old_elem))
                    used_new.add(id(new_elem))
                    break
        
        # PASS 3: Match by structural fingerprint
        for old_elem in old_elems:
            if id(old_elem) in used_old:
                continue
                
            for new_elem in new_elems:
                if (id(new_elem) not in used_new and
                    old_elem['structural_fingerprint'] == new_elem['structural_fingerprint'] and
                    old_elem['tag'] == new_elem['tag']):
                    matched.append((old_elem, new_elem))
                    used_old.add(id(old_elem))
                    used_new.add(id(new_elem))
                    break
        
        # PASS 4: Fuzzy matching based on similarity score
        unmatched_old = [e for e in old_elems if id(e) not in used_old]
        unmatched_new = [e for e in new_elems if id(e) not in used_new]
        
        # Create similarity matrix for remaining elements
        for old_elem in unmatched_old:
            best_match = None
            best_score = self.min_similarity
            
            for new_elem in unmatched_new:
                if id(new_elem) in used_new:
                    continue
                
                score = self._calculate_similarity(old_elem, new_elem)
                
                if score > best_score:
                    best_score = score
                    best_match = new_elem
            
            if best_match:
                matched.append((old_elem, best_match))
                used_old.add(id(old_elem))
                used_new.add(id(best_match))
        
        # Remaining elements are additions/removals
        added = [e for e in new_elems if id(e) not in used_new]
        removed = [e for e in old_elems if id(e) not in used_old]
        
        return matched, added, removed
    
    def _calculate_similarity(self, elem1: Dict, elem2: Dict) -> float:
        """Calculate comprehensive similarity score"""
        
        # Must be same tag type
        if elem1['tag'] != elem2['tag']:
            return 0.0
        
        score = 0.0
        
        # 1. Tag match (baseline)
        score += 0.1
        
        # 2. Class similarity (30%)
        classes1 = set(elem1['classes'])
        classes2 = set(elem2['classes'])
        if classes1 or classes2:
            class_overlap = len(classes1 & classes2)
            class_total = len(classes1 | classes2)
            score += (class_overlap / class_total) * 0.3 if class_total > 0 else 0
        
        # 3. Text similarity (25%)
        if elem1['full_text'] and elem2['full_text']:
            text_sim = SequenceMatcher(
                None, 
                elem1['full_text'][:500], 
                elem2['full_text'][:500]
            ).ratio()
            score += text_sim * 0.25
        
        # 4. Path similarity (15%)
        path_sim = SequenceMatcher(None, elem1['path'], elem2['path']).ratio()
        score += path_sim * 0.15
        
        # 5. Structural similarity (15%)
        if elem1['depth'] == elem2['depth']:
            score += 0.08
        if abs(elem1['position'] - elem2['position']) <= 2:
            score += 0.07
        
        # 6. Attribute similarity (15%)
        attrs1 = set(elem1['attrs'].keys())
        attrs2 = set(elem2['attrs'].keys())
        if attrs1 or attrs2:
            attr_overlap = len(attrs1 & attrs2)
            attr_total = len(attrs1 | attrs2)
            score += (attr_overlap / attr_total) * 0.15 if attr_total > 0 else 0
        
        return min(score, 1.0)
    
    def _find_modifications(self, matched: List[Tuple]) -> List[Dict]:
        """Identify what changed in matched elements"""
        modifications = []
        
        for old_elem, new_elem in matched:
            changes = {}
            
            # Check text changes
            if old_elem['full_text'] != new_elem['full_text']:
                changes['text'] = {
                    'old': old_elem['full_text'][:200],
                    'new': new_elem['full_text'][:200]
                }
            
            # Check attribute changes
            old_attrs = old_elem['attrs']
            new_attrs = new_elem['attrs']
            
            added_attrs = set(new_attrs.keys()) - set(old_attrs.keys())
            removed_attrs = set(old_attrs.keys()) - set(new_attrs.keys())
            changed_attrs = {
                k for k in old_attrs.keys() & new_attrs.keys()
                if old_attrs[k] != new_attrs[k]
            }
            
            if added_attrs or removed_attrs or changed_attrs:
                changes['attributes'] = {
                    'added': {k: new_attrs[k] for k in added_attrs},
                    'removed': {k: old_attrs[k] for k in removed_attrs},
                    'changed': {k: {'old': old_attrs[k], 'new': new_attrs[k]} 
                               for k in changed_attrs}
                }
            
            # Check class changes
            old_classes = set(old_elem['classes'])
            new_classes = set(new_elem['classes'])
            if old_classes != new_classes:
                changes['classes'] = {
                    'added': list(new_classes - old_classes),
                    'removed': list(old_classes - new_classes)
                }
            
            if changes:
                modifications.append({
                    'element': {
                        'tag': old_elem['tag'],
                        'id': old_elem['id'],
                        'path': old_elem['path']
                    },
                    'changes': changes
                })
        
        return modifications
    
    def _generate_report(self, matched, added, removed, modified) -> Dict:
        """Generate comprehensive diff report"""
        return {
            'summary': {
                'total_changes': len(added) + len(removed) + len(modified),
                'matched_elements': len(matched),
                'added_elements': len(added),
                'removed_elements': len(removed),
                'modified_elements': len(modified)
            },
            'added': [
                {
                    'tag': e['tag'],
                    'id': e['id'],
                    'classes': e['classes'],
                    'text': e['full_text'][:150],
                    'path': e['path']
                }
                for e in added
            ],
            'removed': [
                {
                    'tag': e['tag'],
                    'id': e['id'],
                    'classes': e['classes'],
                    'text': e['full_text'][:150],
                    'path': e['path']
                }
                for e in removed
            ],
            'modified': modified
        }


# Convenience function
def compare_html(old_html: str, new_html: str, min_similarity: float = 0.6) -> Dict:
    """Quick comparison function"""
    differ = ImprovedHTMLDiffer(min_similarity=min_similarity)
    return differ.compare(old_html, new_html)


if __name__ == "__main__":
    # Example usage
    old_html = """
    <html>
        <body>
            <div id="header" class="main-header">
                <h1>Welcome</h1>
                <p>Original content</p>
            </div>
            <div class="content">
                <article id="post-1">
                    <h2>First Post</h2>
                    <p>This is the first post.</p>
                </article>
            </div>
        </body>
    </html>
    """
    
    new_html = """
    <html>
        <body>
            <div id="header" class="main-header updated">
                <h1>Welcome to Our Site</h1>
                <p>Updated content</p>
            </div>
            <div class="content">
                <article id="post-1">
                    <h2>First Post - Updated</h2>
                    <p>This is the updated first post.</p>
                </article>
                <article id="post-2">
                    <h2>Second Post</h2>
                    <p>This is a new post.</p>
                </article>
            </div>
        </body>
    </html>
    """
    
    result = compare_html(old_html, new_html)
    
    print("=== HTML Diff Report ===")
    print(f"\nSummary:")
    print(f"  Total changes: {result['summary']['total_changes']}")
    print(f"  Elements matched: {result['summary']['matched_elements']}")
    print(f"  Elements added: {result['summary']['added_elements']}")
    print(f"  Elements removed: {result['summary']['removed_elements']}")
    print(f"  Elements modified: {result['summary']['modified_elements']}")
    
    if result['added']:
        print(f"\n{'='*50}")
        print("Added Elements:")
        for elem in result['added']:
            print(f"  - <{elem['tag']}> {elem.get('id', '')} {elem.get('classes', [])}")
            print(f"    Path: {elem['path']}")
            if elem['text']:
                print(f"    Text: {elem['text'][:100]}...")
    
    if result['modified']:
        print(f"\n{'='*50}")
        print("Modified Elements:")
        for mod in result['modified']:
            elem = mod['element']
            print(f"  - <{elem['tag']}> {elem.get('id', '')} at {elem['path']}")
            for change_type, changes in mod['changes'].items():
                print(f"    {change_type}: {changes}")