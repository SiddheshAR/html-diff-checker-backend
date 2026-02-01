from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import HTMLSnapshot
from .capture_service import store_snapshot
from .diff_service import ImprovedHTMLDiffer
from .visual_diff_service import VisualHTMLDiffer, HybridHTMLDiffer  # NEW
from django.http import HttpResponse

class CaptureView(APIView):
    def post(self, request):
        url = request.data.get('url')
        
        if not url:
            return Response({'error': 'URL is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            snapshot = store_snapshot(url)
            return Response({
                'success': True,
                'snapshot_id': snapshot.id,
                'url': snapshot.url,
                'captured_at': snapshot.captured_at
            })
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CompareView(APIView):
    def get(self, request, url):
        snapshots = list(HTMLSnapshot.objects.filter(url=url).order_by('-captured_at')[:2])
        
        if len(snapshots) < 2:
            return Response({'error': 'Need at least 2 snapshots'}, status=status.HTTP_400_BAD_REQUEST)
        
        new_snapshot = snapshots[0]
        old_snapshot = snapshots[1]
        
        differ = ImprovedHTMLDiffer()
        changes = differ.compare(old_snapshot.html_content, new_snapshot.html_content)
        
        return Response({
            'comparison': changes,
            'snapshots': {
                'old': {'id': old_snapshot.id, 'captured_at': old_snapshot.captured_at},
                'new': {'id': new_snapshot.id, 'captured_at': new_snapshot.captured_at}
            }
        })


class SnapshotListView(APIView):
    def get(self, request):
        url = request.query_params.get('url')
        
        if url:
            snapshots = HTMLSnapshot.objects.filter(url=url).order_by('-captured_at')[:10]
        else:
            snapshots = HTMLSnapshot.objects.all().order_by('-captured_at')[:10]
        
        data = [{'id': s.id, 'url': s.url, 'captured_at': s.captured_at} for s in snapshots]
        return Response({'snapshots': data})
    

class VisualCompareView(APIView):
    """Visual diff (human-readable) - NEW!"""
    
    def get(self, request, url):
        snapshots = list(HTMLSnapshot.objects.filter(url=url).order_by('-captured_at')[:2])
        
        if len(snapshots) < 2:
            return HttpResponse(
                '<h1>Error: Need at least 2 snapshots to compare</h1>',
                content_type='text/html'
            )
        
        new_snapshot = snapshots[0]
        old_snapshot = snapshots[1]
        
        # Create visual diff
        visual_differ = VisualHTMLDiffer()
        visual_html = visual_differ.create_visual_diff(
            old_snapshot.html_content,
            new_snapshot.html_content
        )
        
        return HttpResponse(visual_html, content_type='text/html')
class HybridCompareView(APIView):
    """Both structural and visual diff - NEW!"""
    
    def get(self, request, url):
        snapshots = list(HTMLSnapshot.objects.filter(url=url).order_by('-captured_at')[:2])
        
        if len(snapshots) < 2:
            return Response({'error': 'Need at least 2 snapshots'}, status=status.HTTP_400_BAD_REQUEST)
        
        new_snapshot = snapshots[0]
        old_snapshot = snapshots[1]
        
        # Create hybrid comparison
        hybrid_differ = HybridHTMLDiffer()
        result = hybrid_differ.create_full_comparison(
            old_snapshot.html_content,
            new_snapshot.html_content
        )
        
        return Response({
            'structural': result['structural'],
            'visual_html': result['visual_html'],
            'snapshots': {
                'old': {'id': old_snapshot.id, 'captured_at': old_snapshot.captured_at},
                'new': {'id': new_snapshot.id, 'captured_at': new_snapshot.captured_at}
            }
        })
